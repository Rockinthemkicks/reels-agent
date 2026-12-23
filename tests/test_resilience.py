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
