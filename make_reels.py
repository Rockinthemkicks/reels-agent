"""Scan trends → pick the earliest strong one → script → voice → B-roll →
render → send to Telegram for approval. Run every few hours."""
import shutil
import uuid

from reels import learn, render, review, state, trends, visuals, voice, writer
from reels.config import WORK_DIR, load_config


def radar_message(ranked: list[dict], errors: list[str]) -> str:
    if not ranked:
        msg = "📡 Trend radar: nothing strong enough right now."
    else:
        msg = "📡 Trend radar (best first)\n"
        for t in ranked[:6]:
            msg += (f"\n• {t['topic']} — score {t['score']} | {t['stage']} | growth ×{t['growth']} "
                    f"| {', '.join(t['sources'])}\n   {t['why']}")
    if errors:
        msg += "\n\n⚠️ Sources that failed: " + "; ".join(e[:120] for e in errors)
    return msg


def make_one(trend: dict, cfg: dict, drafts: dict) -> None:
    draft_id = uuid.uuid4().hex[:8]
    work = WORK_DIR / draft_id
    work.mkdir(parents=True, exist_ok=True)
    print(f"[reel] {draft_id}: {trend['topic']}")

    script = writer.write_script(trend, cfg, learn.learnings(drafts))
    mp3 = work / "voice.mp3"
    words = voice.narrate(script["narration"], mp3, cfg)

    total = render.audio_length(mp3) + 0.5
    times = render.scene_times(script["scenes"], words, total)
    used, clips = set(), []
    for i, (sc, (a, b)) in enumerate(zip(script["scenes"], times)):
        url = visuals.find_clip(sc["broll"], used, b - a)
        if not url:
            raise RuntimeError(f"No stock footage found for '{sc['broll']}'")
        clips.append(visuals.download(url, work / f"clip{i:02d}.mp4"))

    out = render.build_reel(script["scenes"], words, mp3, clips, work / "reel.mp4", cfg)

    summary = (f"🎬 {script['youtube_title']}\n"
               f"Trend: {trend['topic']} ({trend['stage']}, score {trend['score']})\n\n"
               f"{publish_caption(script)}\n\n"
               "Check these facts before posting:\n" +
               "\n".join(f"• {f}" for f in script.get("fact_check", [])[:6]))
    tg = review.send_draft(draft_id, out, summary)

    drafts[draft_id] = {"created": state.now_iso(), "day": state.today(), "status": "pending",
                        "trend": {k: trend[k] for k in ("topic", "angle", "score", "stage", "sources")},
                        "script": script, "telegram": tg}
    shutil.rmtree(work, ignore_errors=True)


def publish_caption(script: dict) -> str:
    return script["caption"] + "\n" + " ".join("#" + t.lstrip("#") for t in script["hashtags"])


def main():
    cfg = load_config()
    drafts = state.load("drafts", {})

    signals, errors = trends.collect(cfg)
    trends.update_history(signals)
    learn.refresh_stats(drafts)

    made = [d["trend"]["topic"] for d in drafts.values()]
    ranked = trends.rank(signals, cfg, made)
    state.save("last_radar", {"at": state.now_iso(), "ranked": [
        {k: t[k] for k in ("topic", "score", "stage", "growth", "sources", "why")} for t in ranked]})

    review.send_text(radar_message(ranked, errors))
    top = ", ".join(f"{t['topic']} ({t['stage']})" for t in ranked[:3])
    print(f"[report] finding: top trends: {top or 'none above the bar'}")
    for err in errors[:3]:
        print(f"[report] blocked: trend source problem: {str(err)[:200]}")

    made_today = sum(1 for d in drafts.values() if d["day"] == state.today())
    room = cfg["max_reels_per_day"] - made_today
    picks = [t for t in ranked if t["score"] >= cfg["min_trend_score"]][:max(room, 0)]
    if not picks:  # every report must say what was drafted, or why nothing was (approved 2026-12-09)
        why = (f"today's limit of {cfg['max_reels_per_day']} is already reached" if room <= 0
               else f"no trend scored {cfg['min_trend_score']} or more")
        print(f"[report] did: no reel drafted this run: {why}")
    for trend in picks:
        try:
            make_one(trend, cfg, drafts)
            print(f"[report] did: drafted a reel about \"{trend['topic']}\" ({trend['stage']}), sent for approval")
        except Exception as e:
            print(f"[reel] failed: {e}")
            print(f"[report] blocked: couldn't make \"{trend['topic']}\": {str(e)[:200]}")
            review.send_text(f"⚠️ Couldn't make a reel about “{trend['topic']}”: {str(e)[:500]}")
        state.save("drafts", drafts)  # save after each so nothing is lost
    state.save("drafts", drafts)
    print("[report] next: waiting for your ✅ / ❌ in Telegram")


if __name__ == "__main__":
    main()
