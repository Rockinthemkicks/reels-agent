# Workflow 02: Publish approved reels

**Goal:** Approved reels live on every connected platform.

**Who:** Publisher (`process_approvals.py`).

**Schedule:** Hourly.

## Steps
1. Read ✅/🕒/❌ taps. 🕒 clears an old draft without teaching the writer anything; ❌ means "avoid topics like this".
2. Post approved; record links.
3. Report only failures (posts are already confirmed in Telegram).

## Inputs and outputs
In: Telegram taps. Out: posts, `state/`.

## How we know it worked
No approved reel waits more than 2 hours; platform errors are logged as mistakes.

## Improvement notes
- 2026-12-07: Workflow doc created with the Agent Handbook.
- 2026-12-22: Taps are saved before they are marked read; results are saved per platform (no double posts); Telegram retries with backoff. (owner approved 2026-12-22)
- 2026-12-24: 🕒 Outdated button added; drafts already waiting get it on the first hourly run. (owner approved 2026-12-24)
- 2026-12-25: When Instagram refuses an upload (ProcessingFailedError or a 5xx), it is tried 3 times in fresh containers, then again on later hourly runs (4 runs in all). Only the refused platform is retried. (owner approved 2026-12-25)
- 2026-12-27: Taps are read without a saved offset and confirmed after saving. Telegram can restart its numbering at random after a week without taps, which would make an old offset discard new ones. Suspected, not proven, for the taps that went missing on Dec 26-27: the tap that got through was numbered 24473411, above the old offset. Each tap is now logged.
