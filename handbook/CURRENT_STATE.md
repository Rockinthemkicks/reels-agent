# Current state — The Attention Index (reels agent)

Updated 2026-12-22. Agents update this after significant work.

- Brand: The Attention Index (Instagram theattentionindexmedia, Facebook Page, separate YouTube account).
- Live since 2026-12-07: YouTube, Facebook and Instagram posting connected; TikTok setup in progress.
- Every draft needs the owner's ✅ before posting.
- Agent Handbook and team log added 2026-12-07.
- 2026-12-18: Five series formats live (`reels/formats.py`): Early Signal, Why Is Everyone Talking About…?, The 40-Second Catch-Up, Wait, That's Real?, Today's Index / The Week's Index (Sundays). Each draft logs its `format`; Telegram drafts show the series name; reels open with a series title card. 7-day duplicate check runs before drafting.
- 2026-12-18: New editing style live: ~2.2 s cuts with zoom/pan, Wikimedia Commons photos of the real subject (credited in captions), whooshes, pop-in captions, progress bar, livelier voice settings, banned stock phrases. Music plays only once tracks are added to `assets/music/` (none yet).
- As of 2026-12-18: 19 drafts were waiting for approval and none had posted; YouTube key rejected 2026-12-15 (invalid_grant); TikTok not connected.
- 2026-12-22: Publisher rewritten so a dropped Telegram connection can't lose a tap or post a reel twice; Telegram calls retry with backoff; non-UTF-8 clip titles no longer stop a render. 28 drafts pending, none posted yet. At least one Skip tap was lost on Dec 18. YouTube still needs a new sign-in (invalid_grant). TikTok passed the Dec 21 connection check, but posting to it is off in config.yaml.
- 2026-12-23: New drafts pause while 10 or more are waiting for the owner (`pause_drafting_at` in config.yaml), with one Telegram reminder per pause. 28 were waiting, so drafting is paused now.
- 2026-12-24: 🕒 Outdated button in Telegram clears an old draft without counting as a dislike. Waiting drafts get the new buttons on the first hourly "Post approved reels" run after the change is merged.
- 2026-12-25: TikTok posting switched on (owner), in `inbox` mode: approved reels land in her TikTok drafts and she adds the caption and posts. All four platforms passed the connection check the same day, YouTube included. Refused Instagram uploads are now retried. First reels posted Dec 24-25.
