"""Scan trends → pick the earliest strong one → script → voice → B-roll →
render → send to Telegram for approval. Run every few hours."""
import shutil
import uuid

from reels import formats, learn, render, review, state, trends, visuals, voice, writer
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


def make_one(trend: dict, cfg: dict, drafts: dict, fmt_key: str, roundup: list[dict] | None = None) -> None:
    """Draft one reel. With `roundup`, it's a Today's/Week's Index covering those topics."""
    draft_id = uuid.uuid4().hex[:8]
    work = WORK_DIR / draft_id
    work.mkdir(parents=True, exist_ok=True)
    series = formats.FORMATS[fmt_key]["name"]
    print(f"[reel] {draft_id}: [{series}] {trend['topic']}")

    if roundup:
        script = writer.write_roundup(roundup, cfg, learn.learnings(drafts), fmt_key)
    else:
        script = writer.write_script(trend, cfg, learn.learnings(drafts), fmt_key)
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

    out = render.build_reel(script["scenes"], words, mp3, clips, work / "reel.mp4", cfg, series=series)

    what = (f"Topics: {'; '.join(t['topic'] for t in roundup)}" if roundup
            else f"Trend: {trend['topic']} ({trend['stage']}, score {trend['score']})")
    new_line = f"\nNew since last time: {trend['whats_new']}" if trend.get("whats_new") else ""
    summary = (f"🎬 [{series}] {script['youtube_title']}\n{what}{new_line}\n\n"
               f"{publish_caption(script)}\n\n"
               "Check these facts before posting:\n" +
               "\n".join(f"• {f}" for f in script.get("fact_check", [])[:6]))
    tg = review.send_draft(draft_id, out, summary)

    drafts[draft_id] = {"created": state.now_iso(), "day": state.today(), "status": "pending",
                        "format": fmt_key,
                        "trend": {k: trend.get(k, "") for k in ("topic", "angle", "score", "stage", "sources")},
                        "script": script, "telegram": tg}
    if roundup:
        drafts[draft_id]["topics"] = [t["topic"] for t in roundup]
    shutil.rmtree(work, ignore_errors=True)


def plan_drafts(ranked: list[dict], room: int, made_today: int, cfg: dict) -> list[tuple]:
    """Turn the ranked radar into today's drafts: (trend, format, roundup topics or None).

    Rule 5: the day's second draft becomes Today's Index (The Week's Index on Sundays) when at least
    3 eligible topics are left over after the single reels. The daily cap is unchanged.
    """
    eligible = [t for t in ranked if t["score"] >= cfg["min_trend_score"]]
    plan = []
    if room <= 0:
        return plan
    fc = cfg.get("formats", {})
    roundup_on = fc.get("roundups", True)
    slots = list(range(made_today, made_today + room))  # 0-based slot numbers for today
    i = 0
    for slot in slots:
        is_roundup_slot = roundup_on and slot == 1
        if is_roundup_slot:
            sunday = formats.is_sunday()
            key = formats.roundup_format(sunday)
            if sunday:
                week = formats.week_top(state.load("radar_week", {}), formats.ROUNDUP_SIZE[key])
                topics = list(reversed(week))  # countdown: last listed = number one
            else:
                topics = eligible[i:i + formats.ROUNDUP_SIZE[key]]
            if len(topics) >= formats.ROUNDUP_SIZE[key]:
                head = {"topic": formats.FORMATS[key]["name"] + " " + state.today(), "angle": "roundup",
                        "score": "", "stage": "roundup", "sources": sorted({s for t in topics for s in t["sources"]})}
                plan.append((head, key, topics))
                if not sunday:
                    i += len(topics)
                continue
        if i < len(eligible):
            t = eligible[i]
            plan.append((t, formats.choose_format(t), None))
            i += 1
    return plan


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
    formats.remember_radar(ranked)
    state.save("last_radar", {"at": state.now_iso(), "ranked": [
        {k: t[k] for k in ("topic", "score", "stage", "growth", "sources", "why")} for t in ranked]})

    review.send_text(radar_message(ranked, errors))
    top = ", ".join(f"{t['topic']} ({t['stage']})" for t in ranked[:3])
    print(f"[report] finding: top trends: {top or 'none above the bar'}")
    for err in errors[:3]:
        print(f"[report] blocked: trend source problem: {str(err)[:200]}")

    made_today = sum(1 for d in drafts.values() if d["day"] == state.today())
    room = cfg["max_reels_per_day"] - made_today
    plan = []
    if room > 0:
        # 7-day duplicate check (approved 2026-12-18): drop repeats unless there's a clear new development
        candidates = [t for t in ranked if t["score"] >= cfg["min_trend_score"]][:8]
        kept, notes = formats.drop_duplicates(candidates, drafts, cfg)
        for n in notes:
            print(f"[report] finding: {n}")
        plan = plan_drafts(kept, room, made_today, cfg)
    if not plan:  # every report must say what was drafted, or why nothing was (approved 2026-12-09)
        why = (f"today's limit of {cfg['max_reels_per_day']} is already reached" if room <= 0
               else f"no new (non-repeat) trend scored {cfg['min_trend_score']} or more")
        print(f"[report] did: no reel drafted this run: {why}")
    for trend, fmt_key, roundup in plan:
        series = formats.FORMATS[fmt_key]["name"]
        try:
            make_one(trend, cfg, drafts, fmt_key, roundup)
            print(f"[report] did: drafted a {series} reel about \"{trend['topic']}\" ({trend['stage']}), "
                  "sent for approval")
        except Exception as e:
            print(f"[reel] failed: {e}")
            print(f"[report] blocked: couldn't make \"{trend['topic']}\" ({series}): {str(e)[:200]}")
            review.send_text(f"⚠️ Couldn't make a reel about “{trend['topic']}”: {str(e)[:500]}")
        state.save("drafts", drafts)  # save after each so nothing is lost
    state.save("drafts", drafts)
    print("[report] next: waiting for your ✅ / ❌ in Telegram")


if __name__ == "__main__":
    main()
