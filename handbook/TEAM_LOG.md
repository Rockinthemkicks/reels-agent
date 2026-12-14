# Team Log

Written by the agents; rebuilt after every report. Raw data: `team_log/reports.jsonl`, `team_log/learnings.jsonl`. Decisions: [`team_log/decisions.md`](team_log/decisions.md).

## Lessons (active)

- **#5** (2026-12-09, Manager → Publisher): Meta check errors have different fixes. 'Cannot parse access token' means the saved key is malformed or truncated, so re-paste it. 'Session invalidated' means a password change or Facebook security reset, so regenerate the token. '(#10) needs pages_read_engagement' means the app or token lacks that permission, so re-authorize with it. Name the likely cause in the report instead of repeating the raw error.
- **#6** (2026-12-09, Manager → Publisher): Only request Instagram fields the endpoint supports (account_type caused a #100 error). After any Meta password change or reconnect, run Workflow 06 by hand to confirm all platforms before the next posting window.
- **#7** (2026-12-09, Manager → Publisher): A platform with no keys yet (➖) is 'not connected', not a failure. Report it as a finding and don't fail the whole run for it. Only ❌ wrong account or rejected key should block.
- **#9** (2026-12-09, Manager → Trend Scout + Writer): Every report must name the topic drafted (or say none was drafted and why). 'Run finished' alone is not enough for the owner to act on.
- **#10** (2026-12-10, Claude (engineer)): Reddit closed self-service API keys in Nov 2025; use Bluesky trends or Google News RSS for free trend signals instead
- **#12** (2026-12-14, Manager → Trend Scout + Writer): A 401 from ElevenLabs means the voice key is rejected (expired, revoked or out of quota). Don't keep retrying topics on every run. Report it as NEEDS ATTENTION, tell the owner to check the ElevenLabs key and plan, and leave the topics undrafted. Dec 10-11 lost four runs this way.
- **#13** (2026-12-14, Manager → Trend Scout + Writer): Google News returns 429 when called too often. Call it once per run, reuse the last good result if it fails, report it as one 'source down' line, and continue with the other sources.
- **#14** (2026-12-14, Manager → Publisher): A one-off 'Connection reset by peer' on a Workflow 02 run is a transient network error. Retry up to 3 times with a short wait before failing. Only escalate if the next hourly run also fails or an approved reel has waited more than 2 hours.
- **#15** (2026-12-14, Manager → Trend Scout + Writer): Before drafting, compare the topic with drafts from the last 7 days. Don't draft the same subject or a near-duplicate angle (Primitive accumulation twice, boxing twice, GTA VI three times) unless there is a clear new development, and say what is new.
- **#16** (2026-12-14, Manager → Insights): Facebook insights error '(#10) needs pages_read_user_content or Page Public Content Access' means the token lacks that permission. Add it to the System User token and regenerate it. Report that cause instead of the raw error.

## Recent problems

- 2026-12-14 06:00 **Publisher** (workflow 02): Run failed (exit 1). Last output:   File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/requests/sessions.py", line 784, in send |     r = adapter.send(request, **kwargs) |         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ |   File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12
- 2026-12-09 10:38 **Publisher** (workflow 06): instagram: ❌ Instagram rejected the keys: (#100) Tried accessing nonexisting field (account_type); Run failed (exit 1). Last output: [report] blocked: instagram: ❌ Instagram rejected the keys: (#100) Tried accessing nonexisting field (account_type) | [report] finding: tiktok: ➖ keys missing | ✅ yout
- 2026-12-09 10:31 **Publisher** (workflow 06): facebook: ❌ Facebook rejected the keys: Error validating access token: The session has been invalidated because the user changed their password or Facebook has changed the session for security reasons.; instagram: ❌ Instagram rejected the keys: Error validating access token: The session has been inv
- 2026-12-08 16:25 **Publisher** (workflow 06): instagram: ❌ Instagram rejected the keys: (#10) This endpoint requires the 'pages_read_engagement' permission or the 'Page Public Content Access' feature or the 'Page Public Metadata Access' feature. Refer to https://developers.facebook.com/docs/apps/review/login-permissions#manage-pages, https://de
- 2026-12-08 11:39 **Publisher** (workflow 06): facebook: ❌ Facebook rejected the keys: Invalid OAuth access token - Cannot parse access token; instagram: ❌ Instagram rejected the keys: Invalid OAuth access token - Cannot parse access token; Run failed (exit 1). Last output: [report] blocked: instagram: ❌ Instagram rejected the keys: Invalid OAut

## Reports (newest first)

```
[Trend Scout + Writer] Finished — 2026-12-14 12:01 · Workflow 01
• Did: no reel drafted this run: today's limit of 2 is already reached
• Key findings: top trends: The Hunt for Gollum trailer (rising), Avengers: Doomsday and Doctor Doom Fortnite crossover (early), Iron Lung explained (early)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: nothing
```

```
[Manager] Finished — 2026-12-14 11:00 · Workflow weekly review
• Did:
   – Weekly review of the team log
   – New lesson: A 401 from ElevenLabs means the voice key is rejected (expired, revoked or out of quota). Don't keep retrying topics on every run. Report it as NEEDS ATTENTION, tell the owner to check the ElevenLabs key and plan, and leave the topics undrafted. Dec 10-11 lost four runs this way.
   – New lesson: Google News returns 429 when called too often. Call it once per run, reuse the last good result if it fails, report it as one 'source down' line, and continue with the other sources.
   – New lesson: A one-off 'Connection reset by peer' on a Workflow 02 run is a transient network error. Retry up to 3 times with a short wait before failing. Only escalate if the next hourly run also fails or an approved reel has waited more than 2 hours.
   – New lesson: Before drafting, compare the topic with drafts from the last 7 days. Don't draft the same subject or a near-duplicate angle (Primitive accumulation twice, boxing twice, GTA VI three times) unless there is a clear new development, and say what is new.
   – New lesson: Facebook insights error '(#10) needs pages_read_user_content or Page Public Content Access' means the token lacks that permission. Add it to the System User token and regenerate it. Report that cause instead of the raw error.
   – Retired lesson #8 (Stale: Reddit is now off by default and replaced by Bluesky and Google News (PR #8), so the instruction to work around it no longer applies.)
   – Retired lesson #11 (Raw mistake; replaced by the clear retry rule for transient connection resets.)
• Key findings:
   – The Trend Scout kept producing: about 10 drafts on 9 topics (Spider-Man, GTA VI, boxing, Punch the monkey, Avengers: Doomsday and others), nearly all tagged early or rising. Reddit is replaced by Bluesky and Google News (PR #8). Two things broke: ElevenLabs returned 401 on four runs (Dec 10-11, no drafts made, fixed by Dec 11 18:03) and Google News returned 429 twice. Those four runs were logged as plain 'Finished'. No agent filed zero reports. The reports show no ✅/❌ taps, so I can't give an approval rate or rejection reasons. Insights (Dec 14) shows Instagram with 0 posts and 0 followers this week, and Facebook insights failed on a permission error. There is no earlier week to compare against. So I can't tell whether nothing was approved or something is wrong with posting. Please check this.
   – Trend Scout + Writer: Topic choice is good: the 'late' Game Awards story was correctly left out. But Primitive accumulation was drafted twice (Dec 9), boxing twice (Dec 11, Dec 13) and GTA VI three times, so check recent drafts before writing another. When a run fails, the Did line should say 'no reel drafted: reason' instead of 'Run finished' (Dec 10-11 voice failures).
   – Publisher: Only one Workflow 02 report this week: a connection reset on Dec 14 06:00. Please confirm the next hourly run recovered and no approved reel waited more than 2 hours. Workflow 06 was all green by Dec 9; the next Monday check is the thing to watch.
   – Insights: The Sunday run reported, which is good. Facebook failed with #10 asking for 'pages_read_user_content', not the permission the doc lists. Instagram showing 0 posts and 0 followers needs a sanity check against the live account.
   – Claude (engineer): Replacing Reddit quickly was the right call. The reports show Google News firing (and hitting 429) but never show Bluesky signal counts, so confirm Bluesky is actually contributing.
   – Waiting for your OK (in decisions.md): Workflow 01 / make_reels.py: if voicing or rendering fails for every candidate, end the report as NEEDS ATTENTION (not 'Finished') with the likely cause, e.g. ElevenLabs 401 means check the key. / Workflow 01 doc: document the daily cap of 2 drafts and when it resets. The cap was hit at the 18:03 run most days, and about eight later runs this week only reported 'limit reached'. / Workflow 01 / make_reels.py: add a 7-day duplicate-topic check before drafting, and include a one-line safety screen result (politics, tragedy, crime, medical, minors) in the draft message. Primitive accumulation was drafted twice. / Workflow 02 / process_approvals.py: retry network errors 3 times with backoff before failing the run. / Workflow 07 doc: replace the permission note with 'pages_read_user_content or Page Public Content Access, plus read_insights, instagram_manage_insights and pages_read_engagement' (the Dec 14 error was #10 for pages_read_user_content). / Workflow 07 / social/insights.py: when posts or followers read 0, add a line saying whether the posts were really absent or the read failed.
• Next:
   – Owner: tap ✅/❌ on the pending drafts. Reports show about 10 drafts but no approvals or posts, and Instagram shows 0 posts this week, so I can't yet give an approval rate.
   – Owner: check the ElevenLabs key and plan. It returned 401 on four runs on Dec 10-11, and the cause is unknown.
   – Owner/Insights: add the missing Facebook permission to the token and re-run Workflow 07 by hand. Use the next Sunday run to get a first week-over-week comparison.
   – Publisher: confirm the Dec 14 connection reset didn't leave an approved reel unposted, and re-run Workflow 06 on Monday.
   – Trend Scout: confirm Bluesky counts appear in reports and make failed runs say 'no reel drafted: reason'.
   – No agent filed zero reports this week.
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-14 08:47 · Workflow 01
• Did: no reel drafted this run: today's limit of 2 is already reached
• Key findings: top trends: Avengers: Doomsday hype and the 'DunesDay' ticket rush (rising), Iron Lung movie explained (early), Evil Gotham Chess bot vs Mittens, and Jynxzi vs Hikaru (early)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: nothing
```

```
[Insights] Finished — 2026-12-14 07:00 · Workflow 07
• Did: read this week's Instagram/Facebook numbers (since 2026-12-07)
• Key findings: Instagram @theattentionindexmedia: 0 posts this week, 0 followers
• Next: the weekly manager review turns these into lessons for the next videos
• Blocked: Facebook insights failed: (#10) This endpoint requires the 'pages_read_user_content' permission or the 'Page Public Content Access' feature. Refer to https://developers.facebook.com/docs/apps/review/login-permissions#manage-pa
```

```
[Trend Scout + Writer] Finished — 2026-12-14 06:01 · Workflow 01
• Did: no reel drafted this run: today's limit of 2 is already reached
• Key findings: top trends: Dick Van Dyke turns 101 (rising), Iron Lung movie explained (early), Avengers: Doomsday / Doctor Doom hype (early)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: nothing
```

```
[Publisher] NEEDS ATTENTION — 2026-12-14 06:00 · Workflow 02
• Blocked: Run failed (exit 1). Last output:   File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/requests/sessions.py", line 784, in send |     r = adapter.send(request, **kwargs) |         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ |   File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/requests/adapters.py", line 711, in send |     raise ConnectionError(err, request=request) | requests.exceptions.ConnectionError: ('Connection aborted.', ConnectionResetError(104, 'Connection reset by peer'))
• Links: https://github.com/Rockinthemkicks/reels-agent/actions/runs/49291952516
```

```
[Trend Scout + Writer] Finished — 2026-12-14 00:00 · Workflow 01
• Did: no reel drafted this run: today's limit of 2 is already reached
• Key findings: top trends: Dick Van Dyke turns 101 (rising), Avengers: Doomsday hype (Doctor Doom, Magneto, Thor) (rising), Iron Lung explained (early)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-13 18:03 · Workflow 01
• Did:
   – drafted a reel about "Avengers: Doomsday hype" (rising), sent for approval
   – drafted a reel about "Heavyweight boxing names surging" (early), sent for approval
• Key findings: top trends: Avengers: Doomsday hype (rising), Heavyweight boxing names surging (early), Army–Navy Game (early)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: trend source problem: google_news: 429 Client Error: Too Many Requests for url: https://news.google.com/rss?hl=en-US&gl=US&ceid=US%3Aen
```

```
[Trend Scout + Writer] Finished — 2026-12-13 15:59 · Workflow 01
• Did: no reel drafted this run: today's limit of 2 is already reached
• Key findings: top trends: Avengers: Doomsday hype ahead of December 18 (rising), GTA VI hype: the soundtrack album, the airport and Jason & Lucia (rising), Heavyweight boxing names surging on Wikipedia (early)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-13 12:01 · Workflow 01
• Did: no reel drafted this run: today's limit of 2 is already reached
• Key findings: top trends: Heavyweight boxing names trending (early), Avengers: Doomsday new trailers (early), GTA VI hype: airport and album (early)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-13 06:01 · Workflow 01
• Did: no reel drafted this run: today's limit of 2 is already reached
• Key findings: top trends: Heavyweight boxing buzz (Joshua, Fury, Usyk, Wilder, Bakole) (early), GTA VI: The Album and the airport (early), The Game Awards 2026 reveals (late)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-13 00:01 · Workflow 01
• Did: no reel drafted this run: today's limit of 2 is already reached
• Key findings: top trends: Heavyweight boxing buzz (Fury, Joshua, Usyk, Wilder) (early), Game Awards 2026 biggest reveals (late), GTA VI music and airport (late)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-12 22:16 · Workflow 01
• Did: no reel drafted this run: today's limit of 2 is already reached
• Key findings: top trends: Heavyweight boxing buzz (early), TIME Person of the Year: Dario Amodei (early), Why sunsets start getting later before the shortest day (early)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-12 18:03 · Workflow 01
• Did:
   – drafted a reel about "Punch the monkey" (early), sent for approval
   – drafted a reel about "Grand Theft Auto VI: The Album" (early), sent for approval
• Key findings: top trends: Punch the monkey (early), Grand Theft Auto VI: The Album (early), The Game Awards 2026 reveals (late)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-12 12:01 · Workflow 01
• Did: no reel drafted this run: today's limit of 2 is already reached
• Key findings: top trends: The Game Awards 2026 biggest reveals (late), Punch the monkey (early), Avengers: Doomsday hype and Doctor Doom (rising)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-12 06:01 · Workflow 01
• Did: no reel drafted this run: today's limit of 2 is already reached
• Key findings: top trends: The Game Awards 2026 biggest reveals (late), Punch the monkey (early), Joshua beats Tyson Fury (rising)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-12 03:10 · Workflow 01
• Did: no reel drafted this run: today's limit of 2 is already reached
• Key findings: top trends: Punch the monkey goes viral (early), The Game Awards 2026 biggest reveals (late), GTA VI: The Album lineup (early)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-12 00:00 · Workflow 01
• Did: no reel drafted this run: today's limit of 2 is already reached
• Key findings: top trends: The Game Awards 2026 biggest reveals (late), Doctor Doom everywhere (Avengers: Doomsday and Marvel Rivals) (early), GTA VI music and soundtrack reveal (early)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-11 18:03 · Workflow 01
• Did:
   – drafted a reel about "Fury, Usyk and Joshua boxing talk" (rising), sent for approval
   – drafted a reel about "Spaceballs: The New One" (early), sent for approval
• Key findings: top trends: Fury, Usyk and Joshua boxing talk (rising), Spaceballs: The New One (early), Gotye sues Doechii over 'Anxiety' sample (rising)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-11 12:01 · Workflow 01
• Did: Run finished
• Key findings: top trends: Voyager 1 phones home (early), 401(k) provider cyber incident lockout (rising), Game Awards big announcements (rising)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked:
   – couldn't make "Voyager 1 phones home": 401 Client Error: Unauthorized for url: https://api.elevenlabs.io/v1/text-to-speech/g14YnDYCsy3k7XLlcKlO/with-timestamps
   – couldn't make "401(k) provider cyber incident lockout": 401 Client Error: Unauthorized for url: https://api.elevenlabs.io/v1/text-to-speech/g14YnDYCsy3k7XLlcKlO/with-timestamps
```

```
[Trend Scout + Writer] Finished — 2026-12-11 09:40 · Workflow 01
• Did: Run finished
• Key findings: top trends: Spaceballs: The New One / Mel Brooks (early), Time Person of the Year (early), Passport data leak of high-profile figures (rising)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked:
   – couldn't make "Spaceballs: The New One / Mel Brooks": 401 Client Error: Unauthorized for url: https://api.elevenlabs.io/v1/text-to-speech/g14YnDYCsy3k7XLlcKlO/with-timestamps
   – couldn't make "Time Person of the Year": 401 Client Error: Unauthorized for url: https://api.elevenlabs.io/v1/text-to-speech/g14YnDYCsy3k7XLlcKlO/with-timestamps
```

```
[Trend Scout + Writer] Finished — 2026-12-11 06:01 · Workflow 01
• Did: no reel drafted this run: no trend scored 2.0 or more
• Key findings: top trends: NASA IMAP finds new structures at the edge of the solar system (early), How much RAM was in your first computer? (early), Voyager 1 is sending data to Earth again (early)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: trend source problem: google_news: 429 Client Error: Too Many Requests for url: https://news.google.com/rss?hl=en-US&gl=US&ceid=US%3Aen
```

```
[Trend Scout + Writer] Finished — 2026-12-11 00:01 · Workflow 01
• Did: Run finished
• Key findings: top trends: GTA 6 sweeps The Game Awards 2026 (rising), Cyberattacks hitting government systems (rising), Nvidia's Jensen Huang pay cut to $1 (rising)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked:
   – couldn't make "GTA 6 sweeps The Game Awards 2026": 401 Client Error: Unauthorized for url: https://api.elevenlabs.io/v1/text-to-speech/g14YnDYCsy3k7XLlcKlO/with-timestamps
   – couldn't make "Cyberattacks hitting government systems": 401 Client Error: Unauthorized for url: https://api.elevenlabs.io/v1/text-to-speech/g14YnDYCsy3k7XLlcKlO/with-timestamps
```

```
[Trend Scout + Writer] Finished — 2026-12-10 18:01 · Workflow 01
• Did: no reel drafted this run: no trend scored 2.0 or more
• Key findings: top trends: Game Awards 2026 reveals and winners (rising), Nvidia CEO Jensen Huang: $1 pay and congressional testimony (rising), Geminid meteor shower (early)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-10 17:19 · Workflow 01
• Did: Run finished
• Key findings: top trends: The Game Awards 2026 and Half-Life 3 rumors (rising), Nvidia CEO Jensen Huang's $1 pay and the chip smuggling pledge (rising), Geminid meteor shower (early)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked:
   – couldn't make "The Game Awards 2026 and Half-Life 3 rumors": 401 Client Error: Unauthorized for url: https://api.elevenlabs.io/v1/text-to-speech/g14YnDYCsy3k7XLlcKlO/with-timestamps
   – couldn't make "Nvidia CEO Jensen Huang's $1 pay and the chip smuggling pledge": 401 Client Error: Unauthorized for url: https://api.elevenlabs.io/v1/text-to-speech/g14YnDYCsy3k7XLlcKlO/with-timestamps
```

```
[Trend Scout + Writer] Finished — 2026-12-10 12:01 · Workflow 01
• Did: drafted a reel about "GTA VI at the Game Awards" (rising), sent for approval
• Key findings: top trends: GTA VI at the Game Awards (rising), Nvidia cuts Jensen Huang's pay to $1 / AI sell-off (rising), NASA ends Mars Odyssey mission (early)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: nothing
```

```
[Claude (engineer)] Finished — 2026-12-10 11:36 · Workflow 01
• Did: Swapped the trend radar's Reddit source for Bluesky trending topics and Google News top stories (PR #8); Reddit off by default
• Next: After merge, check the next Trend radar run shows bluesky and google_news signal counts
• Blocked: Reddit API needs Reddit's approval (Responsible Builder Policy); not pursuing
```

```
[Trend Scout + Writer] Finished — 2026-12-10 11:24 · Workflow 01
• Did: no reel drafted this run: no trend scored 2.0 or more
• Key findings:
   – source down: reddit: Reddit is blocking us (add REDDIT_CLIENT_ID/REDDIT_CLIENT_SECRET to make it work)
   – top trends: Super El Niño forecast for 2027 (early), Concert ticket prices and Ticketmaster sales (early)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-09 21:18 · Workflow 01
• Did: drafted a reel about "Primitive accumulation (Wikipedia spike)" (early), sent for approval
• Key findings:
   – source down: reddit: Reddit is blocking us (add REDDIT_CLIENT_ID/REDDIT_CLIENT_SECRET to make it work)
   – top trends: Primitive accumulation (Wikipedia spike) (early), Iraq bans GTA VI (early), Barbara Corcoran's business rule (early)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: nothing
```

```
[Manager] Finished — 2026-12-09 15:11 · Workflow weekly review
• Did:
   – Weekly review of the team log
   – New lesson: Meta check errors have different fixes. 'Cannot parse access token' means the saved key is malformed or truncated, so re-paste it. 'Session invalidated' means a password change or Facebook security reset, so regenerate the token. '(#10) needs pages_read_engagement' means the app or token lacks that permission, so re-authorize with it. Name the likely cause in the report instead of repeating the raw error.
   – New lesson: Only request Instagram fields the endpoint supports (account_type caused a #100 error). After any Meta password change or reconnect, run Workflow 06 by hand to confirm all platforms before the next posting window.
   – New lesson: A platform with no keys yet (➖) is 'not connected', not a failure. Report it as a finding and don't fail the whole run for it. Only ❌ wrong account or rejected key should block.
   – New lesson: Reddit's rising endpoint returned 403 on all runs this week. Don't keep calling it unchanged. Note it once as a known-down source and rely on Wikipedia, Google Trends and YouTube until it is fixed.
   – New lesson: Every report must name the topic drafted (or say none was drafted and why). 'Run finished' alone is not enough for the owner to act on.
   – Retired lesson #1 (Raw mistake; covered by the clearer Meta token-error lesson. Keys now pass.)
   – Retired lesson #2 (Raw mistake; covered by the Meta token-error lesson (permission cause). Resolved Dec 9.)
   – Retired lesson #3 (Raw mistake; covered by the Meta token-error lesson (invalidated session). Resolved Dec 9.)
   – Retired lesson #4 (Raw mistake; covered by the lesson on requesting only supported Instagram fields. Resolved Dec 9.)
• Key findings:
   – The Trend Scout kept the pipeline running: it drafted reels on Spider-Man: Beyond the Spider-Verse and Primitive accumulation, plus a Dec 8 17:09 run that reported only 'Run finished', and sent them for approval. Most of the week went to getting social connections right. Workflow 06 failed four times (Dec 8-9) on Meta key problems: unparseable token, a missing permission, an invalidated session and a bad API field. By Dec 9 15:06 YouTube, Facebook, Instagram and TikTok all checked ✅ as the brand accounts. The Reddit trend source returned 403 on every Scout run and has not been fixed. The reports don't show approvals, skips, posts or views, so I can't say whether the owner approved anything or how reels performed.
   – Publisher: Connection checks were clear and each failure was specific, and all four platforms were green by Dec 9. Two issues: the run exits 1 when TikTok is only 'keys missing' (not connected yet, not broken), and the first Instagram check broke on a bad field (account_type), which looks like a code problem rather than a key problem.
   – Trend Scout + Writer: Topics are consistently tagged 'early', which is what we want. The Dec 8 17:09 report said only 'Run finished' with no drafted topic, so the owner can't tell what was sent. Reddit has returned 403 on every run and is reported only as a blocker. Also check candidates against the politics and tragedy rules before drafting (e.g. Ganges water treaty, the United 777 diversion, and Primitive accumulation, which was drafted).
   – Waiting for your OK (in decisions.md): Workflow 06 / check.py: treat '➖ keys missing' as informational so the run exits 0 unless a key is wrong or rejected. / Workflow 01 / make_reels.py: fix or replace the Reddit source (an authenticated API call or a different source), and print a single 'source down' line instead of a recurring blocker. / Workflow 01: require the drafted topic and its stage in the 'Did' line of every report. / 00_INDEX.md: workflows 06 and 07 link without the 'workflows/' prefix used by 01-03, so the links are inconsistent. Align them. / Workflow 07: add a note that the Instagram/Facebook insights read needs the pages_read_engagement permission (the #10 error), so Sunday's run doesn't hit it.
• Next:
   – Watch the first Sunday social-insights run (Workflow 07) and confirm it can read Instagram and Facebook stats with the new keys.
   – Owner: tap ✅/❌ on pending drafts so the next review has approval and skip data.
   – Trend Scout: decide how to handle the Reddit 403, and screen candidate topics against the safety rules before drafting.
   – Publisher: re-run Workflow 06 on Monday to confirm all four platforms stay green.
• Blocked: nothing
```

```
[Publisher] Finished — 2026-12-09 15:06 · Workflow 06
• Did: Run finished
• Key findings:
   – youtube: ✅ The Attention Index (@theattentionindex)
   – facebook: ✅ Page "The Attention Index"
   – instagram: ✅ @theattentionindexmedia
   – tiktok: ✅ "The Attention Index" (display name)
• Blocked: nothing
```

```
[Publisher] Finished — 2026-12-09 14:43 · Workflow 06
• Did: Run finished
• Key findings:
   – youtube: ✅ The Attention Index (@theattentionindex)
   – facebook: ✅ Page "The Attention Index"
   – instagram: ✅ @theattentionindexmedia
   – tiktok: ✅ "The Attention Index" (display name)
• Blocked: nothing
```

```
[Publisher] Finished — 2026-12-09 12:54 · Workflow 06
• Did: Run finished
• Key findings:
   – youtube: ✅ The Attention Index (@theattentionindex)
   – facebook: ✅ Page "The Attention Index"
   – instagram: ✅ @theattentionindexmedia
   – tiktok: ➖ keys missing
• Blocked: nothing
```

```
[Publisher] NEEDS ATTENTION — 2026-12-09 10:38 · Workflow 06
• Key findings:
   – youtube: ✅ The Attention Index (@theattentionindex)
   – facebook: ✅ Page "The Attention Index"
   – tiktok: ➖ keys missing
• Blocked:
   – instagram: ❌ Instagram rejected the keys: (#100) Tried accessing nonexisting field (account_type)
   – Run failed (exit 1). Last output: [report] blocked: instagram: ❌ Instagram rejected the keys: (#100) Tried accessing nonexisting field (account_type) | [report] finding: tiktok: ➖ keys missing | ✅ youtube: The Attention Index (@theattentionindex) | ✅ facebook: Page "The Attention Index" | ❌ instagram: Instagram rejected the keys: (#100) Tried accessing nonexisting field (account_type) | ➖ tiktok: keys missing
• Links: https://github.com/Rockinthemkicks/reels-agent/actions/runs/48364059527
```

```
[Publisher] NEEDS ATTENTION — 2026-12-09 10:31 · Workflow 06
• Key findings:
   – youtube: ✅ The Attention Index (@theattentionindex)
   – tiktok: ➖ keys missing
• Blocked:
   – facebook: ❌ Facebook rejected the keys: Error validating access token: The session has been invalidated because the user changed their password or Facebook has changed the session for security reasons.
   – instagram: ❌ Instagram rejected the keys: Error validating access token: The session has been invalidated because the user changed their password or Facebook has changed the session for security reasons.
   – Run failed (exit 1). Last output: [report] blocked: instagram: ❌ Instagram rejected the keys: Error validating access token: The session has been invalidated because the user changed their password or Facebook has changed the session for security reasons. | [report] finding: tiktok: ➖ keys missing | ✅ youtube: The Attention Index (@theattentionindex) | ❌ facebook: Facebook rejected the keys: Error validating access token: The session has been invalidated because the user changed their password or Facebook has changed the session for security reasons. | ❌ instagram: Instagram rejected the keys: Error validating access token: The session has been invalidated because the user changed their password or Facebook has changed the s
• Links: https://github.com/Rockinthemkicks/reels-agent/actions/runs/48362720607
```

```
[Trend Scout + Writer] Finished — 2026-12-09 05:55 · Workflow 01
• Did: drafted a reel about "Primitive accumulation" (early), sent for approval
• Key findings: top trends: Primitive accumulation (early), United 777 diverts three times to Alaska (early), Ganges water treaty between India and Bangladesh (early)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: trend source problem: reddit: 403 Client Error: Blocked for url: https://www.reddit.com/rising/?limit=75
```

```
[Trend Scout + Writer] Finished — 2026-12-08 17:09 · Workflow 01
• Did: Run finished
• Key findings: top trends: Ramayana (2026 film) (early), MLB lockout: what happens when baseball stops (early), HBO 6-part Nicole Kidman / Hugh Grant thriller (early)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: trend source problem: reddit: 403 Client Error: Blocked for url: https://www.reddit.com/rising/?limit=75
```

```
[Publisher] NEEDS ATTENTION — 2026-12-08 16:25 · Workflow 06
• Key findings:
   – youtube: ✅ The Attention Index (@theattentionindex)
   – facebook: ✅ Page "The Attention Index"
   – tiktok: ➖ keys missing
• Blocked:
   – instagram: ❌ Instagram rejected the keys: (#10) This endpoint requires the 'pages_read_engagement' permission or the 'Page Public Content Access' feature or the 'Page Public Metadata Access' feature. Refer to https://developers.facebook.com/docs/apps/review/login-permissions#manage-pages, https://developers.facebook.com/docs/apps/review/feature#reference-PAGES_ACCESS and https://developers.facebook.com/docs/apps/review/feature#page-public-metadata-access for details.
   – Run failed (exit 1). Last output: [report] blocked: instagram: ❌ Instagram rejected the keys: (#10) This endpoint requires the 'pages_read_engagement' permission or the 'Page Public Content Access' feature or the 'Page Public Metadata Access' feature. Refer to https://developers.facebook.com/docs/apps/review/login-permissions#manage-pages, https://developers.facebook.com/docs/apps/review/feature#reference-PAGES_ACCESS and https://developers.facebook.com/docs/apps/review/feature#page-public-metadata-access for details. | [report] finding: tiktok: ➖ keys missing | ✅ youtube: The Attention Index (@theattentionindex) | ✅ facebook: Page "The Attention Index" | ❌ instagram: Instagram rejected the keys: (#10) This endpoint requires
• Links: https://github.com/Rockinthemkicks/reels-agent/actions/runs/48186491254
```

```
[Publisher] NEEDS ATTENTION — 2026-12-08 11:39 · Workflow 06
• Key findings:
   – youtube: ✅ The Attention Index (@theattentionindex)
   – tiktok: ➖ keys missing
• Blocked:
   – facebook: ❌ Facebook rejected the keys: Invalid OAuth access token - Cannot parse access token
   – instagram: ❌ Instagram rejected the keys: Invalid OAuth access token - Cannot parse access token
   – Run failed (exit 1). Last output: [report] blocked: instagram: ❌ Instagram rejected the keys: Invalid OAuth access token - Cannot parse access token | [report] finding: tiktok: ➖ keys missing | ✅ youtube: The Attention Index (@theattentionindex) | ❌ facebook: Facebook rejected the keys: Invalid OAuth access token - Cannot parse access token | ❌ instagram: Instagram rejected the keys: Invalid OAuth access token - Cannot parse access token | ➖ tiktok: keys missing
• Links: https://github.com/Rockinthemkicks/reels-agent/actions/runs/48132710257
```

```
[Trend Scout + Writer] Finished — 2026-12-08 04:56 · Workflow 01
• Did: drafted a reel about "Spider-Man: Beyond the Spider-Verse" (early), sent for approval
• Key findings: top trends: Spider-Man: Beyond the Spider-Verse (early), Ramayana (2026 film) (early), New Cyberpunk 2077 game confirmed for 2027 (early)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: trend source problem: reddit: 403 Client Error: Blocked for url: https://www.reddit.com/rising/?limit=75
```

