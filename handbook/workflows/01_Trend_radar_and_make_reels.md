# Workflow 01: Trend radar and make reels

**Goal:** Drafts about rising topics, before they peak.

**Who:** Trend Scout + Writer (`make_reels.py`).

**Schedule:** Every 6 hours.

## Steps
1. Read lessons (handbook context is in every Claude prompt).
2. Pull trend signals, score how early.
3. Write, fact-list, voice, render.
4. Send drafts to Telegram; report topics and stages.

## Inputs and outputs
In: Wikipedia, Google Trends, Reddit, YouTube. Out: drafts in `state/`, Telegram drafts, report.

## How we know it worked
At least one 'early' or 'rising' draft per day; owner approves more than she skips over time.

## Improvement notes
- 2026-12-07: Workflow doc created with the Agent Handbook.
- 2026-12-09: Every report names the drafted topic and stage, or says why nothing was drafted. Reddit counts as 'source down' (one finding line, not a blocker) until REDDIT_CLIENT_ID/SECRET are added. (Owner-approved.)
