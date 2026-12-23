# Workflow 01: Trend radar and make reels

**Goal:** Drafts about rising topics, before they peak.

**Who:** Trend Scout + Writer (`make_reels.py`).

**Schedule:** Every 6 hours.

## Steps
1. Read lessons (handbook context is in every Claude prompt).
2. Pull trend signals, score how early.
3. Drop repeats of anything drafted in the last 7 days (unless there's a clear new development).
4. Pick a series per topic (`reels/formats.py`); the day's 2nd draft becomes Today's Index (Sunday: The Week's Index) when 3+ eligible topics are left over. Daily cap: 2.
5. Write with the series beat sheet, fact-list, voice, render with the series title card.
6. Send drafts to Telegram; report topics, series and stages.

## Inputs and outputs
In: Wikipedia, Google Trends, Reddit, YouTube. Out: drafts in `state/`, Telegram drafts, report.

## How we know it worked
At least one 'early' or 'rising' draft per day; owner approves more than she skips over time.

## Improvement notes
- 2026-12-07: Workflow doc created with the Agent Handbook.
- 2026-12-09: Every report names the drafted topic and stage, or says why nothing was drafted. Reddit counts as 'source down' (one finding line, not a blocker) until REDDIT_CLIENT_ID/SECRET are added. (Owner-approved.)
- 2026-12-18: Five series formats and a 7-day duplicate check added. (Owner-approved.)
- 2026-12-22: Non-UTF-8 text from stock clips no longer stops a render; a failed Telegram status message no longer ends the run. (owner approved 2026-12-22)
- 2026-12-23: Drafting pauses while 10 or more drafts are waiting; one Telegram reminder lists them. (owner approved 2026-12-22)
