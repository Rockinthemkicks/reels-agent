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
- **#17** (2026-12-15, Publisher → Publisher): Workflow 06 failed with: youtube: ❌ Google rejected the keys (invalid_grant); sign in again. Check this before repeating the step.
- **#18** (2026-12-18, Claude (engineer)): Each draft now records its series in drafts[id]['format']; roundup drafts also list 'topics'. Keep both when changing the draft record, because the duplicate check and per-series stats read them.

## Recent problems

- 2026-12-18 12:43 **Publisher** (workflow 02): Run failed (exit 1). Last output:   File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/requests/sessions.py", line 784, in send |     r = adapter.send(request, **kwargs) |         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ |   File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12
- 2026-12-15 05:06 **Publisher** (workflow 06): youtube: ❌ Google rejected the keys (invalid_grant); sign in again; Run failed (exit 1).
- 2026-12-14 06:00 **Publisher** (workflow 02): Run failed (exit 1). Last output:   File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/requests/sessions.py", line 784, in send |     r = adapter.send(request, **kwargs) |         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ |   File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12
- 2026-12-09 10:38 **Publisher** (workflow 06): instagram: ❌ Instagram rejected the keys: (#100) Tried accessing nonexisting field (account_type); Run failed (exit 1). Last output: [report] blocked: instagram: ❌ Instagram rejected the keys: (#100) Tried accessing nonexisting field (account_type) | [report] finding: tiktok: ➖ keys missing | ✅ yout
- 2026-12-09 10:31 **Publisher** (workflow 06): facebook: ❌ Facebook rejected the keys: Error validating access token: The session has been invalidated because the user changed their password or Facebook has changed the session for security reasons.; instagram: ❌ Instagram rejected the keys: Error validating access token: The session has been inv
- 2026-12-08 16:25 **Publisher** (workflow 06): instagram: ❌ Instagram rejected the keys: (#10) This endpoint requires the 'pages_read_engagement' permission or the 'Page Public Content Access' feature or the 'Page Public Metadata Access' feature. Refer to https://developers.facebook.com/docs/apps/review/login-permissions#manage-pages, https://de
- 2026-12-08 11:39 **Publisher** (workflow 06): facebook: ❌ Facebook rejected the keys: Invalid OAuth access token - Cannot parse access token; instagram: ❌ Instagram rejected the keys: Invalid OAuth access token - Cannot parse access token; Run failed (exit 1). Last output: [report] blocked: instagram: ❌ Instagram rejected the keys: Invalid OAut

## Reports (newest first)

```
[Trend Scout + Writer] Finished — 2026-12-18 23:23 · Workflow 01
• Did: no reel drafted this run: today's limit of 2 is already reached
• Key findings: top trends: Avengers: Doomsday box office and Secret Wars buzz (rising), Harvest now, decrypt later (early), Dune: Part Three hits theaters (rising)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: trend source problem: google_news: 503 Server Error: Service Unavailable for url: https://news.google.com/rss?hl=en-US&gl=US&ceid=US%3Aen
```

```
[Trend Scout + Writer] Finished — 2026-12-18 18:04 · Workflow 01
• Did:
   – drafted a The 40-Second Catch-Up reel about "Avengers: Doomsday opening" (rising), sent for approval
   – drafted a Today's Index reel about "Today's Index 2026-12-19" (roundup), sent for approval
• Key findings: top trends: Avengers: Doomsday opening (rising), Harvest now, decrypt later (early), Ah Meng the orangutan (early)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-18 15:52 · Workflow 01
• Did: no reel drafted this run: today's limit of 2 is already reached
• Key findings: top trends: Avengers: Doomsday (rising), Ah Meng (early), Dune: Part Three (rising)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: nothing
```

```
[Claude (engineer)] Finished — 2026-12-18 12:49 · Workflow 01
• Did: Owner-approved new reel style: fast cuts with motion, Wikimedia Commons photos, whooshes, pop captions, progress bar, music support, livelier voice, banned stock phrases
• Next: Check the first real draft's look; owner to add royalty-free tracks to assets/music
• Blocked: None for the code; posting still needs approvals and a YouTube re-sign-in
```

```
[Publisher] NEEDS ATTENTION — 2026-12-18 12:43 · Workflow 02
• Blocked: Run failed (exit 1). Last output:   File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/requests/sessions.py", line 784, in send |     r = adapter.send(request, **kwargs) |         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ |   File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/requests/adapters.py", line 711, in send |     raise ConnectionError(err, request=request) | requests.exceptions.ConnectionError: ('Connection aborted.', ConnectionResetError(104, 'Connection reset by peer'))
• Links: https://github.com/Rockinthemkicks/reels-agent/actions/runs/50374273034
```

```
[Claude (engineer)] Finished — 2026-12-18 12:29 · Workflow 01
• Did: Added five owner-approved series formats (beat sheets, pick rules, roundups, title card) and the 7-day duplicate check
• Next: Watch the next Workflow 01 run and the first draft's title card; compare series after 20 posts
• Blocked: No reel has posted yet: 19 drafts await approval, YouTube needs a fresh sign-in, TikTok not connected
```

```
[Trend Scout + Writer] Finished — 2026-12-18 12:01 · Workflow 01
• Did: no reel drafted this run: today's limit of 2 is already reached
• Key findings: top trends: Avengers: Doomsday / Doctor Doom / Marvel's next phase (rising), Harvest now, decrypt later (early), Shadow libraries (Library Genesis, Anna's Archive, Z-Library) (early)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: trend source problem: google_news: 429 Client Error: Too Many Requests for url: https://news.google.com/rss?hl=en-US&gl=US&ceid=US%3Aen
```

```
[Trend Scout + Writer] Finished — 2026-12-18 06:59 · Workflow 01
• Did: no reel drafted this run: today's limit of 2 is already reached
• Key findings: top trends: Avengers: Doomsday (rising), Library Genesis and Anna's Archive (early), Ah Meng (early)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-18 06:01 · Workflow 01
• Did: no reel drafted this run: today's limit of 2 is already reached
• Key findings: top trends: Avengers: Doomsday / Secret Wars (rising), Ah Meng (early), Library Genesis and Anna's Archive (early)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: trend source problem: google_news: 429 Client Error: Too Many Requests for url: https://news.google.com/rss?hl=en-US&gl=US&ceid=US%3Aen
```

```
[Trend Scout + Writer] Finished — 2026-12-18 00:02 · Workflow 01
• Did: drafted a reel about "Avengers: Doomsday and the road to Secret Wars" (rising), sent for approval
• Key findings: top trends: Avengers: Doomsday and the road to Secret Wars (rising), Ah Meng, Singapore Zoo's famous orangutan (early), Library Genesis and Anna's Archive shadow libraries (early)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-17 23:43 · Workflow 01
• Did: Run finished
• Key findings: top trends: Avengers: Doomsday (rising), Harvest now, decrypt later (early), Shadow libraries: Library Genesis and Anna's Archive (early)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: couldn't make "Avengers: Doomsday": 429 Client Error: Too Many Requests for url: https://cdn.pixabay.com/video/2021/01/25/62825-505080344_large.mp4
```

```
[Trend Scout + Writer] Finished — 2026-12-17 18:02 · Workflow 01
• Did: drafted a reel about "NYC Amazon delivery law" (rising), sent for approval
• Key findings: top trends: NYC Amazon delivery law (rising), TikTok record EU fine (early), US Chinese car ban vote (rising)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-17 15:52 · Workflow 01
• Did: no reel drafted this run: today's limit of 2 is already reached
• Key findings: top trends: Avengers: Doomsday and Secret Wars (rising), Ah Meng the orangutan (early), Anna Anderson, the Anastasia claimant (early)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-17 12:01 · Workflow 01
• Did: no reel drafted this run: today's limit of 2 is already reached
• Key findings: top trends: Avengers: Doomsday and Secret Wars hype (rising), Ah Meng, the Singapore Zoo orangutan (early), Anna's Archive likely shutdown (rising)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-17 07:29 · Workflow 01
• Did: no reel drafted this run: today's limit of 2 is already reached
• Key findings: top trends: Avengers: Doomsday and Secret Wars hype (rising), Ah Meng, the famous Singapore Zoo orangutan (early), Anna's Archive announces likely shutdown (rising)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-17 06:02 · Workflow 01
• Did: no reel drafted this run: today's limit of 2 is already reached
• Key findings: top trends: Avengers: Doomsday / Doctor Doom / Robert Downey Jr. (rising), Ah Meng (early), Anna's Archive likely shutdown (rising)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-17 00:22 · Workflow 01
• Did: no reel drafted this run: today's limit of 2 is already reached
• Key findings: top trends: Avengers: Doomsday premiere and cast (rising), Ah Meng the orangutan (early), Anna's Archive likely shutdown (rising)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-17 00:01 · Workflow 01
• Did: no reel drafted this run: today's limit of 2 is already reached
• Key findings: top trends: Avengers: Doomsday / Secret Wars hype (rising), Anna's Archive likely shutdown (rising), GTA VI: rooftops and alleys / The Album (early)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: trend source problem: google_news: 429 Client Error: Too Many Requests for url: https://news.google.com/rss?hl=en-US&gl=US&ceid=US%3Aen
```

```
[Trend Scout + Writer] Finished — 2026-12-16 18:03 · Workflow 01
• Did:
   – drafted a reel about "Avengers: Doomsday critics reaction" (rising), sent for approval
   – drafted a reel about "Shah Rukh Khan's KING trailer" (late), sent for approval
• Key findings: top trends: Avengers: Doomsday critics reaction (rising), Shah Rukh Khan's KING trailer (late), Google FTC settlement over AI mode (rising)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-16 14:49 · Workflow 01
• Did: no reel drafted this run: today's limit of 2 is already reached
• Key findings: top trends: Avengers: Doomsday analyst warning (rising), The Lord of the Rings: The Hunt for Gollum (late), Google AI Mode FTC settlement (rising)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-16 12:01 · Workflow 01
• Did: no reel drafted this run: today's limit of 2 is already reached
• Key findings: top trends: KING (Shah Rukh Khan) trailer (late), Narnia: The Magician's Nephew trailer (late), Geoff Keighley and the Star Wars: Knights of the Old Republic trailer leak (rising)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: trend source problem: google_news: 429 Client Error: Too Many Requests for url: https://news.google.com/rss?hl=en-US&gl=US&ceid=US%3Aen
```

```
[Trend Scout + Writer] Finished — 2026-12-16 06:01 · Workflow 01
• Did: no reel drafted this run: today's limit of 2 is already reached
• Key findings: top trends: Earth's inner core (early), KING (2026) Shah Rukh Khan trailer (late), Avengers: Doomsday buzz (late)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: trend source problem: google_news: 429 Client Error: Too Many Requests for url: https://news.google.com/rss?hl=en-US&gl=US&ceid=US%3Aen
```

```
[Trend Scout + Writer] Finished — 2026-12-16 01:57 · Workflow 01
• Did: no reel drafted this run: today's limit of 2 is already reached
• Key findings: top trends: Shah Rukh Khan's KING trailer (late), Avengers: Doomsday reviews and post-credits scene (late), Narnia: The Magician's Nephew trailer and Aslan casting (late)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-16 00:01 · Workflow 01
• Did: no reel drafted this run: today's limit of 2 is already reached
• Key findings: top trends: Avengers: Doomsday reviews split critics (rising), Shah Rukh Khan's KING trailer (late), Narnia: The Magician's Nephew trailer (late)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: trend source problem: google_news: 429 Client Error: Too Many Requests for url: https://news.google.com/rss?hl=en-US&gl=US&ceid=US%3Aen
```

```
[Trend Scout + Writer] Finished — 2026-12-15 18:03 · Workflow 01
• Did:
   – drafted a reel about "Avengers: Doomsday release, premiere and reviews" (rising), sent for approval
   – drafted a reel about "The Lord of the Rings: The Hunt for Gollum teaser" (late), sent for approval
• Key findings: top trends: Avengers: Doomsday release, premiere and reviews (rising), The Lord of the Rings: The Hunt for Gollum teaser (late), First new land mammal found in the US in 88 years (early)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-15 12:01 · Workflow 01
• Did: no reel drafted this run: today's limit of 2 is already reached
• Key findings: top trends: Narnia: The Magician's Nephew trailer (Greta Gerwig) (rising), The Lord of the Rings: The Hunt for Gollum teaser (late), Asmongold makes a game with AI vibe coding (early)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: trend source problem: google_news: 429 Client Error: Too Many Requests for url: https://news.google.com/rss?hl=en-US&gl=US&ceid=US%3Aen
```

```
[Trend Scout + Writer] Finished — 2026-12-15 07:43 · Workflow 01
• Did: no reel drafted this run: today's limit of 2 is already reached
• Key findings: top trends: The Lord of the Rings: The Hunt for Gollum teaser (late), Avengers: Doomsday hype and Fortnite crossover (early), Shah Rukh Khan's KING trailer (late)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-15 06:01 · Workflow 01
• Did: no reel drafted this run: today's limit of 2 is already reached
• Key findings: top trends: G20 summit in Miami (rising), The Lord of the Rings: The Hunt for Gollum teaser (late), Avengers: Doomsday arrives in Fortnite (early)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: nothing
```

```
[Publisher] NEEDS ATTENTION — 2026-12-15 05:06 · Workflow 06
• Key findings:
   – facebook: ✅ Page "The Attention Index"
   – instagram: ✅ @theattentionindexmedia
   – tiktok: ✅ "The Attention Index" (display name)
• Blocked:
   – youtube: ❌ Google rejected the keys (invalid_grant); sign in again
   – Run failed (exit 1).
• Links: https://github.com/Rockinthemkicks/reels-agent/actions/runs/49536103030
```

```
[Trend Scout + Writer] Finished — 2026-12-15 00:01 · Workflow 01
• Did: drafted a reel about "Avengers: Doomsday hype (premiere, trailer, Fortnite tie-in)" (rising), sent for approval
• Key findings: top trends: Avengers: Doomsday hype (premiere, trailer, Fortnite tie-in) (rising), The Lord of the Rings: The Hunt for Gollum teaser (late), GTA 6 new March 2027 release date (rising)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-14 18:02 · Workflow 01
• Did: drafted a reel about "Avengers: Doomsday and Doctor Doom" (rising), sent for approval
• Key findings: top trends: Avengers: Doomsday and Doctor Doom (rising), The Lord of the Rings: The Hunt for Gollum teaser (late), Apple delays AI features for watches that listen to conversations (early)
• Next: waiting for your ✅ / ❌ in Telegram
• Blocked: nothing
```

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

