"""Reads your ✅/🕒/❌ taps in Telegram and publishes approved reels.

Order matters: every tap is written to the drafts file before the Telegram offset moves on, so a crash
can't lose a tap, and each platform's result is saved as it happens, so a crash can't post twice.
"""
from reels import publish, review, state
from reels.config import WORK_DIR, load_config


def record_taps(drafts: dict, tg_state: dict) -> None:
    decisions, offset = review.get_decisions(tg_state["offset"])
    acks = []
    for dec in decisions:
        d = drafts.get(dec["draft_id"])
        if not d or d["status"] != "pending":
            acks.append((dec["callback_id"], "Already handled"))
        elif dec["action"] == "reject":
            d["status"] = "rejected"
            acks.append((dec["callback_id"], "Skipped — I'll avoid topics like this"))
            print(f"[report] did: owner skipped \"{d['trend']['topic']}\"")
        elif dec["action"] == "outdated":  # cleared, but never counted as a dislike (reels/learn.py)
            d["status"] = "outdated"
            acks.append((dec["callback_id"], "Cleared as outdated — the topic still counts as fine"))
            print(f"[report] did: owner cleared \"{d['trend']['topic']}\" as outdated")
        elif dec["action"] == "approve":
            d["status"] = "approved"
            acks.append((dec["callback_id"], "Posting…"))
    state.save("drafts", drafts)      # taps first…
    tg_state["offset"] = offset
    state.save("telegram", tg_state)  # …then never re-read them
    for callback_id, text in acks:
        review.ack(callback_id, text)


def post(draft_id: str, d: dict, drafts: dict, cfg: dict) -> None:
    WORK_DIR.mkdir(exist_ok=True)
    try:
        video = review.download(d["telegram"]["file_id"], WORK_DIR / f"{draft_id}.mp4")
    except Exception as e:  # stays approved, so the next hourly run tries again
        d["fetch_failures"] = d.get("fetch_failures", 0) + 1
        print(f"[report] blocked: couldn't fetch the approved video: {str(e)[:200]}")
        if d["fetch_failures"] >= 3:
            d["status"] = "pending"
            d["fetch_failures"] = 0
            review.notify(f"⚠️ Couldn't fetch the video ({e}). Tap ✅ again to retry.")
        return
    results = d.setdefault("published", {})
    publish.publish_all(video, d["script"], cfg, results, lambda: state.save("drafts", drafts))
    d["status"], d["published_at"] = "published", state.now_iso()
    state.save("drafts", drafts)
    title = d["script"]["youtube_title"]
    done = [p for p, r in results.items() if r["ok"]]
    if done:
        print(f"[report] did: posted \"{title}\" to " + ", ".join(done))
    for p, r in results.items():
        if not r["ok"]:
            print(f"[report] blocked: {p} post failed: {str(r.get('error'))[:200]}")
    head = f"Posted “{title}”" if done else f"⚠️ “{title}” didn't post anywhere"
    review.notify(head + "\n" + "\n".join(
        f"{'✅' if r['ok'] else '❌'} {p}: {r.get('result') or r.get('error')}" for p, r in results.items()))


def main():
    cfg = load_config()
    drafts = state.load("drafts", {})
    tg_state = state.load("telegram", {"offset": 0})
    failed = None
    try:
        record_taps(drafts, tg_state)
    except review.TelegramError as e:  # nothing lost: the taps wait in Telegram for the next hourly run
        failed = e
        print(f"[telegram] couldn't read taps this time: {e}")
    else:
        review.refresh_buttons(drafts)
        state.save("drafts", drafts)
    for draft_id, d in drafts.items():
        if d["status"] == "approved":
            post(draft_id, d, drafts, cfg)
            state.save("drafts", drafts)

    # One missed check is harmless. Several in a row (about 3 hours) is worth an alert.
    if failed:
        tg_state["misses"] = tg_state.get("misses", 0) + 1
    if tg_state.get("misses") and not failed:
        tg_state["misses"] = 0
    if failed or "misses" in tg_state:
        state.save("telegram", tg_state)
    if tg_state.get("misses", 0) >= 3:
        raise SystemExit(f"Telegram unreachable {tg_state['misses']} checks in a row: {failed}")


if __name__ == "__main__":
    main()
