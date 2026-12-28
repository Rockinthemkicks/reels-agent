# Decisions and changes

The owner decides. Claude records approved changes here (newest at the bottom) and the Manager adds
proposals marked PROPOSED. To approve one, tell Claude (or edit it to APPROVED / REJECTED).

### 2026-12-07 — approved by the owner
- APPROVED: Set up the Agent Handbook, workflow docs, team log and I'm finished reports for this project.
- APPROVED: One AI-agnostic knowledge base: each repo's `handbook/` for the project, the private `agent-hq` repo for portfolio-wide rules, goals and the approval queue.
- APPROVED (2026-12-08): Instagram/Facebook stats are read weekly by the agent with the brand Page's own keys; Muse is not connected to the owner's personal Meta account.

### 2026-12-09 15:11 — proposed by the Manager (waiting for the owner)
- APPROVED (2026-12-09, owner): Workflow 06 / check.py: treat '➖ keys missing' as informational so the run exits 0 unless a key is wrong or rejected.
- APPROVED (2026-12-09, owner): Workflow 01 / make_reels.py: fix or replace the Reddit source (an authenticated API call or a different source), and print a single 'source down' line instead of a recurring blocker.
- APPROVED (2026-12-09, owner): Workflow 01: require the drafted topic and its stage in the 'Did' line of every report.
- APPROVED (2026-12-09, owner): 00_INDEX.md: workflows 06 and 07 link without the 'workflows/' prefix used by 01-03, so the links are inconsistent. Align them.
- APPROVED (2026-12-09, owner): Workflow 07: add a note that the Instagram/Facebook insights read needs the pages_read_engagement permission (the #10 error), so Sunday's run doesn't hit it.

### 2026-12-09 — owner approved all 5 proposals above; Claude implemented them (see workflow docs' Improvement notes).

### 2026-12-14 11:00 — proposed by the Manager (waiting for the owner)
- PROPOSED: Workflow 01 / make_reels.py: if voicing or rendering fails for every candidate, end the report as NEEDS ATTENTION (not 'Finished') with the likely cause, e.g. ElevenLabs 401 means check the key.
- PROPOSED: Workflow 01 doc: document the daily cap of 2 drafts and when it resets. The cap was hit at the 18:03 run most days, and about eight later runs this week only reported 'limit reached'.
- PROPOSED: Workflow 01 / make_reels.py: add a 7-day duplicate-topic check before drafting, and include a one-line safety screen result (politics, tragedy, crime, medical, minors) in the draft message. Primitive accumulation was drafted twice.
- PROPOSED: Workflow 02 / process_approvals.py: retry network errors 3 times with backoff before failing the run.
- PROPOSED: Workflow 07 doc: replace the permission note with 'pages_read_user_content or Page Public Content Access, plus read_insights, instagram_manage_insights and pages_read_engagement' (the Dec 14 error was #10 for pages_read_user_content).
- PROPOSED: Workflow 07 / social/insights.py: when posts or followers read 0, add a line saying whether the posts were really absent or the read failed.

### 2026-12-18 — approved by the owner
- APPROVED: Five repeatable series formats: Early Signal; Why Is Everyone Talking About…?; The 40-Second Catch-Up; Wait, That's Real?; Today's Index (The Week's Index on Sundays). Beat sheets and pick rules live in `reels/formats.py`.
- APPROVED: Build them into the repo: format-aware writer (`reels/writer.py`), pick rules and roundups (`make_reels.py`), a series title card (`reels/render.py`). The daily cap stays at 2; the day's 2nd draft becomes the roundup when 3+ eligible topics are left over.
- APPROVED: 7-day duplicate-topic check before drafting (the Manager's 2026-12-14 proposal). A repeat is drafted only with a clear new development, which is shown in the Telegram draft.

### 2026-12-18 (later) — approved by the owner: make reels less "AI-looking"
- APPROVED: Faster editing: a new shot about every 2.2 s, slow zooms and pans, soft whoosh on scene changes, captions that pop in (lower third), a progress bar, and optional royalty-free music from `assets/music/` ducked under the voice.
- APPROVED: Real images: free-licence (public domain, CC0, CC BY, CC BY-SA) Wikimedia Commons photos of the actual subject, credited in the post caption. Never pages about people or fictional characters, never posters, logos or screenshots.
- APPROVED: Livelier ElevenLabs voice settings (stability 0.32, style 0.35, speed 1.08, in config.yaml).
- APPROVED: Human scripts: banned stock phrases, hook templates used as direction not wording, no reuse of recent openers or closers.

### 2026-12-21 02:40 — proposed by the Manager (waiting for the owner)
- PROPOSED: Workflow 01 / make_reels.py: read and write all text files and model output as UTF-8 (replace bad bytes) so The Week's Index stops crashing, and stop retrying an item that failed with the same error in the previous run.
- PROPOSED: Workflow 01 / make_reels.py: when the daily cap of 2 is already reached, exit before pulling trends and log one line in the team log instead of a full Telegram report. About half of this week's Workflow 01 reports were 'limit reached' with nothing new.
- PROPOSED: Workflow 01: when 10 or more drafts are waiting for approval, pause new drafting and send the owner one Telegram reminder listing the pending drafts. At least 19 drafts were waiting on Dec 18 with no posts.
- PROPOSED: Workflow 01 / make_reels.py: retry Pixabay downloads and network timeouts up to 3 times with a short wait, then try another clip, before giving up on a topic.
- PROPOSED: Workflow 02 / process_approvals.py: add the 3-retry-with-backoff handling for network errors. It was proposed on Dec 14 and the same 'connection reset' failed the run again on Dec 18.
- PROPOSED: Workflow 07 / social/insights.py: when posts or followers read 0, add a line saying whether the posts were really absent or the read failed (proposed last week; still missing on Dec 20).
- PROPOSED: OPEN_QUESTIONS.md: the Dec 15 connection check shows TikTok ✅ but the Dec 18 engineer note says TikTok is not connected. The owner should confirm which is right.

### 2026-12-22 — approved by the owner (health audit)
- APPROVED: Telegram retries with exponential backoff in Workflows 01 and 02 (covers the Dec 14 and Dec 21 proposals for Workflow 02).
- APPROVED: Read ffmpeg output as UTF-8 and replace bad bytes (covers the crash part of the Dec 21 proposal; the "stop retrying a repeated error" part is still open).
- APPROVED: Save taps before marking them read, and save results per platform so a reel can't post twice.
- APPROVED: Secret redaction is back in handbook/kit.py: keys are stripped from reports, lessons and Telegram messages. It had been dropped by accident in the Dec 9 kit update. Keep it when syncing the kit between repos.

### 2026-12-22 — approved by the owner (draft pause)
- APPROVED: Pause new drafts while 10 or more are waiting, with one Telegram reminder (the Dec 21 Workflow 01 proposal).

### 2026-12-24 — approved by the owner (outdated button)
- APPROVED: A 🕒 Outdated button clears an old draft without counting as a dislike, in the topics to avoid or in the approval rate by series. ❌ still means "avoid topics like this".

### 2026-12-25 — approved by the owner
- APPROVED (2026-12-25, owner): Retry refused Instagram uploads, and send the Zelda reel to Instagram.
- APPROVED (2026-12-25, owner): Switch TikTok posting on in inbox (drafts) mode.

### 2026-12-28 03:24 — proposed by the Manager (waiting for the owner)
- PROPOSED: Workflow 01: when paused, post one daily reminder instead of per-run reports. Consider cutting runs from every 6h to 2-3 a day while the cap is 2.
- PROPOSED: Workflow 01: cache the last good Google News result on disk and fetch it once per run, so the 429 stops showing as a blocker.
- PROPOSED: Workflow 07: add pages_read_user_content (or Page Public Content Access) to the System User token and regenerate it for Facebook insights.
- PROPOSED: Workflow 01: make Writer JSON parsing tolerant (retry once, then skip the topic).
