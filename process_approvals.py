"""Reads your ✅/❌ taps in Telegram and publishes approved reels."""
from reels import publish, review, state
from reels.config import WORK_DIR, load_config


def main():
    cfg = load_config()
    drafts = state.load("drafts", {})
    tg_state = state.load("telegram", {"offset": 0})

    decisions, tg_state["offset"] = review.get_decisions(tg_state["offset"])
    state.save("telegram", tg_state)  # never re-process the same tap

    for dec in decisions:
        d = drafts.get(dec["draft_id"])
        if not d or d["status"] != "pending":
            review.ack(dec["callback_id"], "Already handled")
            continue
        if dec["action"] == "reject":
            d["status"] = "rejected"
            review.ack(dec["callback_id"], "Skipped — I'll avoid topics like this")
            continue

        review.ack(dec["callback_id"], "Posting…")
        WORK_DIR.mkdir(exist_ok=True)
        try:
            video = review.download(d["telegram"]["file_id"], WORK_DIR / f"{dec['draft_id']}.mp4")
        except Exception as e:
            review.send_text(f"⚠️ Couldn't fetch the video ({e}). Tap ✅ again to retry.")
            continue
        results = publish.publish_all(video, d["script"], cfg)
        d["published"], d["status"] = results, "published"
        d["published_at"] = state.now_iso()
        lines = [f"{'✅' if r['ok'] else '❌'} {p}: {r.get('result') or r.get('error')}"
                 for p, r in results.items()]
        review.send_text(f"Posted “{d['script']['youtube_title']}”\n" + "\n".join(lines))
        state.save("drafts", drafts)

    state.save("drafts", drafts)


if __name__ == "__main__":
    main()
