"""No network, no posting: Telegram and the platforms are faked.  python -m pytest tests -q"""
import copy
import subprocess

import pytest
import requests

import process_approvals as pa
from reels import publish, render, review, state

DRAFT = {"status": "pending", "trend": {"topic": "T"}, "telegram": {"file_id": "f"},
         "script": {"youtube_title": "T", "caption": "c", "hashtags": []}}
CFG = {"publish": {"youtube": True, "facebook": True, "instagram": True, "tiktok": False}}


class Resp:
    def __init__(self, code=200, data=None):
        self.status_code, self.ok, self._d = code, code < 400, data or {"ok": True, "result": []}
        self.content = b"video"

    def json(self):
        return self._d


@pytest.fixture
def env(monkeypatch, tmp_path):
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "123:SECRET")
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "1")
    monkeypatch.setattr(state, "STATE_DIR", tmp_path)
    monkeypatch.setattr(pa, "WORK_DIR", tmp_path / "work")
    monkeypatch.setattr(pa, "load_config", lambda: CFG)
    monkeypatch.setattr(review.time, "sleep", lambda s: None)
    return monkeypatch


def tap(action, uid=5):
    return {"update_id": uid, "callback_query": {"id": "c", "data": f"{action}:d1", "message": {"chat": {"id": 1}}}}


def telegram(mp, updates, drop=()):
    def fake(verb, url, **kw):
        method = url.rsplit("/", 1)[-1]
        if method in drop:
            raise requests.ConnectionError("reset " + url)
        return Resp(data={"ok": True, "result": updates if method == "getUpdates" else {"file_path": "x.mp4"}})
    mp.setattr(review.requests, "request", fake)


def test_backoff_then_success(env):
    waits, calls = [], []
    env.setattr(review.time, "sleep", waits.append)

    def flaky(verb, url, **kw):
        calls.append(1)
        if len(calls) < 4:
            raise requests.ConnectionError("reset")
        return Resp()
    env.setattr(review.requests, "request", flaky)
    assert review._api("getUpdates") == [] and waits == [2, 4, 8]


def test_error_never_shows_token(env):
    telegram(env, [], drop=("getUpdates",))
    with pytest.raises(review.TelegramError) as e:
        review._api("getUpdates")
    assert "SECRET" not in str(e.value)


def test_skip_tap_survives_dropped_ack(env):  # the Dec 18 failure
    state.save("drafts", {"d1": copy.deepcopy(DRAFT)})
    telegram(env, [tap("reject")], drop=("answerCallbackQuery",))
    pa.main()
    assert state.load("drafts", {})["d1"]["status"] == "rejected"
    assert state.load("telegram", {})["offset"] == 6


def test_no_double_post_when_confirmation_fails(env):
    state.save("drafts", {"d1": copy.deepcopy(DRAFT)})
    telegram(env, [tap("approve")], drop=("sendMessage",))
    posts = []
    env.setattr(publish, "PLATFORMS", {n: (lambda v, d, c, n=n: posts.append(n) or "ok") for n in CFG["publish"]})
    pa.main()
    pa.main()  # the same tap arrives again
    assert posts == ["youtube", "facebook", "instagram"]
    assert state.load("drafts", {})["d1"]["status"] == "published"


def test_killed_mid_post_is_not_reposted(env):
    state.save("drafts", {"d1": copy.deepcopy(DRAFT)})
    telegram(env, [tap("approve")])
    posts = []

    def die(*a):
        posts.append("facebook")
        raise KeyboardInterrupt
    fns = {"youtube": lambda *a: posts.append("youtube") or "ok", "facebook": die,
           "instagram": lambda *a: posts.append("instagram") or "ok"}
    env.setattr(publish, "PLATFORMS", fns)
    with pytest.raises(KeyboardInterrupt):
        pa.main()
    telegram(env, [])
    pa.main()
    assert posts == ["youtube", "facebook", "instagram"]
    d = state.load("drafts", {})["d1"]
    assert d["published"]["facebook"]["unsure"] and d["published"]["instagram"]["ok"]


def test_outage_only_alerts_on_third_miss(env):
    telegram(env, [], drop=("getUpdates",))
    pa.main()
    pa.main()
    with pytest.raises(SystemExit):
        pa.main()
    telegram(env, [])
    pa.main()
    assert state.load("telegram", {})["misses"] == 0


def test_non_utf8_ffmpeg_output(tmp_path):  # the Dec 20 failure
    render.run(["python3", "-c", "import sys; sys.stderr.buffer.write(b'title : Caf\\xe9 x')"])
    with pytest.raises(RuntimeError, match="Caf"):
        render.run(["python3", "-c", "import sys; sys.stderr.buffer.write(b'Caf\\xe9'); sys.exit(1)"])


def test_real_clip_with_latin1_title(tmp_path):
    clip = tmp_path / "c.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "testsrc=s=320x240:d=1", "-metadata",
                    "title=CafQ clip", "-pix_fmt", "yuv420p", str(clip)], check=True)
    clip.write_bytes(clip.read_bytes().replace(b"CafQ", b"Caf\xe9"))
    cfg = {"reel": {"width": 180, "height": 320, "fps": 30}}
    assert render.make_shot({"kind": "video", "path": clip, "dur": 1}, tmp_path / "o.mp4", 0, cfg).stat().st_size


def test_pause_and_single_reminder(env):
    import make_reels as mr
    cfg = {"pause_drafting_at": 2}
    sent = []
    env.setattr(review, "notify", lambda t: sent.append(t) or True)
    one = {"a": {**copy.deepcopy(DRAFT), "created": "2026-12-01T00:00"}}
    two = {**one, "b": {**copy.deepcopy(DRAFT), "created": "2026-12-02T00:00"}}
    assert mr.backlog_pause(one, cfg) == 0 and not sent
    assert mr.backlog_pause(two, cfg) == 2 and mr.backlog_pause(two, cfg) == 2
    assert len(sent) == 1
    assert mr.backlog_pause(one, cfg) == 0  # caught up: resumes
    assert mr.backlog_pause(two, cfg) == 2 and len(sent) == 2
    assert mr.backlog_pause(two, {"pause_drafting_at": 0}) == 0


def test_paused_run_makes_no_paid_calls(env):
    import make_reels as mr
    drafts = {str(i): {**copy.deepcopy(DRAFT), "created": f"2026-12-{i:02d}", "day": "2026-12-01"} for i in range(1, 12)}
    state.save("drafts", drafts)
    env.setattr(mr, "load_config", lambda: {"max_reels_per_day": 2, "min_trend_score": 2, "pause_drafting_at": 10})
    env.setattr(mr.trends, "collect", lambda c: ([], []))
    env.setattr(mr.trends, "update_history", lambda s: None)
    env.setattr(mr.trends, "rank", lambda *a: [{"topic": "New", "score": 9, "stage": "early", "growth": 2, "sources": ["x"], "why": "y"}])
    env.setattr(mr.learn, "refresh_stats", lambda d: None)
    env.setattr(mr.formats, "drop_duplicates", lambda *a: pytest.fail("paid check ran"))
    env.setattr(mr, "make_one", lambda *a: pytest.fail("drafted while paused"))
    telegram(env, [])
    mr.main()


def test_outdated_clears_without_a_lesson(env):
    from reels import learn
    drafts = {f"d{i}": {**copy.deepcopy(DRAFT), "format": "todays_index", "trend": {"topic": f"T{i}"}} for i in range(1, 5)}
    state.save("drafts", drafts)
    telegram(env, [{**tap("outdated"), "update_id": 5}])
    env.setattr(publish, "publish_all", lambda *a: pytest.fail("posted an outdated draft"))
    pa.main()
    saved = state.load("drafts", {})
    assert saved["d1"]["status"] == "outdated"
    for d in saved.values():
        d["status"] = "outdated"
    assert learn.learnings(saved) == ""
    for d in saved.values():
        d["status"] = "rejected"
    assert "T1" in learn.learnings(saved) and "0/4 approved" in learn.learnings(saved)


def test_waiting_drafts_get_new_buttons_once(env):
    drafts = {f"d{i}": {**copy.deepcopy(DRAFT), "telegram": {"file_id": "f", "message_id": i}} for i in range(1, 5)}
    drafts["d4"]["status"] = "rejected"
    state.save("drafts", drafts)
    edits, mode = [], {"drop": True}

    def fake(verb, url, **kw):
        if url.endswith("getUpdates"):
            return Resp()
        mid = kw["data"]["message_id"]
        if mid == 2 and mode["drop"]:
            raise requests.ConnectionError("reset")
        edits.append(mid)
        assert f"outdated:d{mid}" in kw["data"]["reply_markup"]
        return Resp(400, {"ok": False, "description": "message to edit not found"}) if mid == 3 else Resp()
    env.setattr(review.requests, "request", fake)
    pa.main()                     # connection drops at the second draft: the run still succeeds
    assert edits == [1]
    mode["drop"] = False
    pa.main()
    pa.main()
    assert edits == [1, 2, 3]     # each once, a deleted message isn't retried, decided drafts untouched


class IG:
    """A fake Meta: refuses the first `refuse` uploads, then accepts."""
    def __init__(self, refuse):
        self.refuse, self.containers, self.uploads, self.published = refuse, 0, 0, []

    def post(self, url, **kw):
        r = Resp(data={"id": "m1"})
        r.text, r.raise_for_status = "", lambda: None
        if "rupload" in url:
            self.uploads += 1
            if self.uploads <= self.refuse:
                r.status_code, r.text = 400, '{"debug_info":{"type":"ProcessingFailedError"}}'
        elif url.endswith("media_publish"):
            self.published.append(kw["data"]["creation_id"])
        else:
            self.containers += 1
            r._d = {"id": f"c{self.containers}"}
        return r

    def get(self, url, **kw):
        return Resp(data={"status_code": "FINISHED"})


def fake_instagram(env, refuse):
    ig = IG(refuse)
    env.setenv("IG_USER_ID", "1")
    env.setenv("FB_PAGE_TOKEN", "t")
    env.setattr(publish.requests, "post", ig.post)
    env.setattr(publish.requests, "get", ig.get)
    env.setattr(publish.time, "sleep", lambda s: None)
    posts = []
    env.setattr(publish, "PLATFORMS", {"youtube": lambda *a: posts.append("youtube") or "ok",
                                       "facebook": lambda *a: posts.append("facebook") or "ok",
                                       "instagram": publish.instagram})
    env.setitem(CFG["publish"], "graph_api_version", "v21.0")
    return ig, posts


def test_instagram_refusal_uses_a_fresh_container(env):  # the Dec 25 failure
    ig, posts = fake_instagram(env, refuse=2)
    state.save("drafts", {"d1": copy.deepcopy(DRAFT)})
    telegram(env, [tap("approve")])
    pa.main()
    assert ig.published == ["c3"] and posts == ["youtube", "facebook"]


def test_refused_upload_is_retried_next_hour_on_instagram_only(env):
    ig, posts = fake_instagram(env, refuse=3)
    state.save("drafts", {"d1": copy.deepcopy(DRAFT)})
    telegram(env, [tap("approve")])
    pa.main()
    d = state.load("drafts", {})["d1"]
    assert d["status"] == "published" and d["published"]["instagram"]["retry"] and not ig.published
    telegram(env, [])
    pa.main()
    pa.main()
    assert ig.published == ["c4"] and posts == ["youtube", "facebook"]
    after = state.load("drafts", {})["d1"]
    assert after["published"]["instagram"]["ok"] and after["published_at"] == d["published_at"]


def test_refused_upload_gives_up_and_says_so_once(env):
    ig, posts = fake_instagram(env, refuse=99)
    sent = []
    env.setattr(review, "notify", lambda t: sent.append(t) or True)
    state.save("drafts", {"d1": copy.deepcopy(DRAFT)})
    telegram(env, [tap("approve")])
    for _ in range(7):
        pa.main()
        telegram(env, [])
    assert ig.uploads == pa.MAX_ROUNDS * 3 and not ig.published
    assert len(sent) == 2 and "stopped trying" in sent[1]


class TapQueue:
    """Telegram's real rule: asking with an offset throws away every tap numbered below it."""
    def __init__(self, *updates):
        self.waiting = list(updates)

    def __call__(self, verb, url, **kw):
        if url.endswith("getUpdates"):
            if "offset" in kw["data"]:
                self.waiting = [u for u in self.waiting if u["update_id"] >= kw["data"]["offset"]]
            return Resp(data={"ok": True, "result": list(self.waiting)})
        return Resp(data={"ok": True, "result": {"file_path": "x.mp4"}})


def test_tap_with_a_lower_number_after_a_quiet_week(env):  # the Dec 27 failure
    state.save("drafts", {"d1": copy.deepcopy(DRAFT)})
    state.save("telegram", {"offset": 24473400})
    q = TapQueue(tap("approve", uid=1200))
    env.setattr(review.requests, "request", q)
    posts = []
    env.setattr(publish, "PLATFORMS", {"youtube": lambda *a: posts.append("youtube") or "ok"})
    pa.main()
    pa.main()
    assert posts == ["youtube"] and not q.waiting
    assert state.load("drafts", {})["d1"]["status"] == "published"
