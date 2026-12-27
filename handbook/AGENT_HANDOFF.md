# Agent handoff — The Attention Index (reels agent)

The last agent to work here leaves notes for the next one: what it did, what's half-done, what to do next, and anything surprising.

## 2026-12-18 — Claude (less AI-looking reels)
- `reels/render.py` rewritten: shots (`make_shot`) with motion, image shots over a blurred background, whooshes, music ducking (`sidechaincompress`), progress bar. `make_reels.plan_shots` splits scenes into ~2.2 s shots; `reels/images.py` finds safe free-licence Commons photos. Writer scenes now return `broll` as a list plus `image` (Wikipedia article title).
- Each reel now downloads ~10-20 stock clips instead of 5-8, so runs take a few minutes longer.
- Tested here with stand-in footage, audio and photos (no API access); not yet seen on a real run.
- Settings in config.yaml under `voice` and `editing`. Music: owner adds tracks to `assets/music/`.

## 2026-12-18 — Claude (series formats)
- Added `reels/formats.py` (five series, pick rules, Week's Index radar memory in `state/radar_week.json`, 7-day duplicate check). The writer, renderer, `make_reels.py` and `learn.py` now use it; the trend clusterer tags each topic `kind` (release / oddity / news / other).
- Settings: `formats.roundups` and `series_card_seconds` in config.yaml; `reel.max_seconds` caps length at 50 s for Telegram's 20 MB limit.
- Not yet seen on a real run: check the next Workflow 01 report and the first draft's title card.
- Open owner decisions (OPEN_QUESTIONS.md): Narnia topics here or Beyond the Lamppost only.

## 2026-12-07 — Claude (setup)
- Added the Agent Handbook, workflow docs, team log and I'm finished reports.
- Next: read CURRENT_STATE.md and TASK_BACKLOG.md, then continue the top open task.

## 2026-12-22 — Claude (audit fixes)
- `process_approvals.py`: taps are saved to drafts.json (new status `approved`) before the Telegram offset moves; then each approved draft is posted. `publish_all` saves each platform's result as it happens. A platform left as `started` by a killed run becomes `unsure`: it is reported for a manual check and never retried.
- `reels/review.py`: 5 tries with 2/4/8/16 s waits; `notify()` is for status messages that must not end a run. Error text never contains the bot token. An outage only fails the run on the third missed check in a row.
- Tests: `PYTHONPATH=. python -m pytest tests -q` (no network, nothing is posted).
- Not yet seen on a live run. Next: after the owner renews the YouTube sign-in, watch the first real approval end to end.

## 2026-12-23 — Claude (draft pause)
- `make_reels.backlog_pause` runs before any paid step and remembers the reminder in `state/backlog.json`. The trend radar still runs and still uses a little Claude credit to rank trends.

## 2026-12-25 — Claude (Instagram upload retries)
- The Zelda reel (233c3a25) reached YouTube and Facebook but Instagram refused the upload with ProcessingFailedError. `publish.UploadRefused` now marks a refused platform `retry`; `process_approvals.retry_refused` tries only that platform on later hourly runs and messages the owner on success or when it gives up.
- If Instagram keeps refusing direct uploads, the fallback to build is `video_url` (Instagram fetches the file from a public link).
- TikTok is on in config.yaml (`inbox` mode). No reel has gone through it yet: check the first upload, the OpenAI wedding reel on Dec 25. The three earlier reels are not sent to TikTok.

## 2026-12-27 — Claude (lost taps)
- The owner reported Post everywhere taps not working. The 14:00 UTC run found none; the 14:01 run, with the fix, found one. CAUSE NOT PROVEN: a stale offset was suspected, but that tap was numbered 24473411, above the saved 24473400. About 11 numbers in between were never seen here, so also check whether another program reads this bot's updates. Every tap is now logged as `[telegram] tap <id>`. `review.get_decisions` no longer sends an offset; `review.confirm` clears taps after they are saved. `offset` in the state file is now only a record.
