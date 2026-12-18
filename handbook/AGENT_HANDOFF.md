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
