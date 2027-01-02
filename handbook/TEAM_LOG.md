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
- **#18** (2026-12-18, Claude (engineer)): Each draft now records its series in drafts[id]['format']; roundup drafts also list 'topics'. Keep both when changing the draft record, because the duplicate check and per-series stats read them.
- **#20** (2026-12-21, Manager → Publisher): YouTube 'invalid_grant' means the saved Google sign-in has expired or been revoked, which can happen when the Google app is still in testing mode. Retrying will not fix it. Report it once as NEEDS ATTENTION, tell the owner to sign in to YouTube again, and keep posting to the other platforms in the meantime.
- **#21** (2026-12-21, Manager → Trend Scout + Writer): A "'utf-8' codec can't decode byte 0xe9" error means a text file or source string contains an accented character (such as é) that was not saved as UTF-8. Read and write files with an explicit UTF-8 encoding and replace bad bytes rather than crash. If the same item fails with the same error in two runs in a row, stop retrying it, report NEEDS ATTENTION once with this likely cause, and carry on with the other topics.
- **#22** (2026-12-21, Manager → Trend Scout + Writer): A 429 from Pixabay on a video download, or a 'write operation timed out' error, is transient. Wait a few seconds, retry up to 3 times, and then try a different clip before giving up on the topic. If the model replies 'Not drafted' with no JSON, log the topic as skipped with that reason, not as a failure.
- **#23** (2026-12-21, Manager → Trend Scout + Writer): Don't draft topics tagged 'late' unless the angle is genuinely new, since the goal is early or rising topics. When every candidate is skipped (daily cap, repeats or failures), the Did line must say so (for example 'no reel drafted: all candidates were repeats') instead of 'Run finished'.
- **#26** (2026-12-27, Claude (engineer)): Read Telegram getUpdates without a saved offset, save the taps, then confirm. Its update numbers can restart at random after a week with no updates, so a stale offset could silently discard taps.
- **#27** (2026-12-28, Manager → Trend Scout + Writer): If the model's reply is not valid JSON (JSONDecodeError), retry once and repair or skip that topic; don't fail the whole run. Report it as a skipped topic.
- **#28** (2026-12-28, Manager → Trend Scout + Writer): While drafting is paused for waiting drafts, send at most one report per day (not every 6h run) and include the draft count and oldest draft age.
- **#29** (2026-12-28, Manager → Insights): If a metric is unavailable (reach '?'), say why (too new, unsupported, permission) and don't rank the post as weakest on missing data.
- **#30** (2026-12-28, Manager → Manager): The 'late' Zelda reel had the best Instagram reach this week (413) despite lesson 23. Judge stage rules against results over several weeks before tightening them.

## Recent problems

- 2026-12-26 00:01 **Trend Scout + Writer** (workflow 01): Run failed (exit 1). Last output:     obj, end = self.raw_decode(s, idx=_w(s, 0).end()) |                ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ |   File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/json/decoder.py", line 354, in raw_decode |     obj, end = self.scan_once(s, idx) |        
- 2026-12-22 04:00 **Publisher** (workflow 02): Run failed (exit 1). Last output:   File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/requests/sessions.py", line 784, in send |     r = adapter.send(request, **kwargs) |         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ |   File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12
- 2026-12-21 15:40 **Publisher** (workflow 06): youtube: ❌ Google rejected the keys (invalid_grant); sign in again; Run failed (exit 1).
- 2026-12-20 06:03 **Trend Scout + Writer** (workflow 01): couldn't make "The Week's Index 2026-12-20" (The Week's Index): 'utf-8' codec can't decode byte 0xe9 in position 2434: invalid continuation byte; Run failed (exit 1).
- 2026-12-18 12:43 **Publisher** (workflow 02): Run failed (exit 1). Last output:   File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/requests/sessions.py", line 784, in send |     r = adapter.send(request, **kwargs) |         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ |   File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12
- 2026-12-15 05:06 **Publisher** (workflow 06): youtube: ❌ Google rejected the keys (invalid_grant); sign in again; Run failed (exit 1).
- 2026-12-14 06:00 **Publisher** (workflow 02): Run failed (exit 1). Last output:   File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/requests/sessions.py", line 784, in send |     r = adapter.send(request, **kwargs) |         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ |   File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12
- 2026-12-09 10:38 **Publisher** (workflow 06): instagram: ❌ Instagram rejected the keys: (#100) Tried accessing nonexisting field (account_type); Run failed (exit 1). Last output: [report] blocked: instagram: ❌ Instagram rejected the keys: (#100) Tried accessing nonexisting field (account_type) | [report] finding: tiktok: ➖ keys missing | ✅ yout
- 2026-12-09 10:31 **Publisher** (workflow 06): facebook: ❌ Facebook rejected the keys: Error validating access token: The session has been invalidated because the user changed their password or Facebook has changed the session for security reasons.; instagram: ❌ Instagram rejected the keys: Error validating access token: The session has been inv
- 2026-12-08 16:25 **Publisher** (workflow 06): instagram: ❌ Instagram rejected the keys: (#10) This endpoint requires the 'pages_read_engagement' permission or the 'Page Public Content Access' feature or the 'Page Public Metadata Access' feature. Refer to https://developers.facebook.com/docs/apps/review/login-permissions#manage-pages, https://de

## Reports (newest first)

```
[Trend Scout + Writer] Finished — 2027-01-02 12:01 · Workflow 01
• Did: no reel drafted this run: paused, 10 drafts are waiting for the owner (limit 10)
• Key findings: top trends: Auld Lang Syne: the song everyone sings and nobody understands (early), Arnel Pineda and Journey (early), Garten of Banban 9 trailer (early)
• Next: waiting for your ✅ / 🕒 / ❌ in Telegram
• Blocked: trend source problem: google_news: 429 Client Error: Too Many Requests for url: https://news.google.com/rss?hl=en-US&gl=US&ceid=US%3Aen
```

```
[Trend Scout + Writer] Finished — 2027-01-02 11:59 · Workflow 01
• Did: no reel drafted this run: paused, 10 drafts are waiting for the owner (limit 10)
• Key findings: top trends: Why New Year's Day is on January 1 (early), Avengers: Doomsday New Year's box office (rising), Historic Rose Bowl postponement (rising)
• Next: waiting for your ✅ / 🕒 / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2027-01-02 06:02 · Workflow 01
• Did: no reel drafted this run: paused, 10 drafts are waiting for the owner (limit 10)
• Key findings: top trends: Auld Lang Syne and New Year traditions (rising), New Year's storm in California (rising), 10,240 player Mario Kart Wii (early)
• Next: waiting for your ✅ / 🕒 / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2027-01-02 00:49 · Workflow 01
• Did: no reel drafted this run: paused, 10 drafts are waiting for the owner (limit 10)
• Key findings: top trends: Why New Year's starts on January 1 (and the songs behind it) (rising), Works from 1931 enter the public domain (early), iPhone 20 Pro leaks (early)
• Next: waiting for your ✅ / 🕒 / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2027-01-02 00:01 · Workflow 01
• Did: no reel drafted this run: paused, 10 drafts are waiting for the owner (limit 10)
• Key findings: top trends: Why we sing Auld Lang Syne (and other New Year traditions) (rising), Journey and Steve Perry: Don't Stop Believin' (early), P-Valley Season 3 finale schedule (rising)
• Next: waiting for your ✅ / 🕒 / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2027-01-01 18:01 · Workflow 01
• Did: no reel drafted this run: paused, 10 drafts are waiting for the owner (limit 10)
• Key findings: top trends: Why we sing Auld Lang Syne and other New Year traditions (rising), Rose Bowl postponed by the California storm (rising), Ahsoka Season 2 trailer (early)
• Next: waiting for your ✅ / 🕒 / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2027-01-01 13:54 · Workflow 01
• Did: no reel drafted this run: paused, 10 drafts are waiting for the owner (limit 10)
• Key findings: top trends: New Year's Eve and Auld Lang Syne (rising), Ahsoka Season 2 trailer (early), UK generational tobacco ban (rising)
• Next: waiting for your ✅ / 🕒 / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2027-01-01 12:00 · Workflow 01
• Did: no reel drafted this run: paused, 10 drafts are waiting for the owner (limit 10)
• Key findings: top trends: Why we celebrate New Year's Eve (rising), UK generational tobacco ban (rising), Ahsoka Season 2 trailer (early)
• Next: waiting for your ✅ / 🕒 / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2027-01-01 06:01 · Workflow 01
• Did: no reel drafted this run: paused, 10 drafts are waiting for the owner (limit 10)
• Key findings: top trends: Why we sing Auld Lang Syne on New Year's Eve (rising), Ahsoka Season 2 trailer (early), Jynxzi vs Hikaru chess with 10 queens (early)
• Next: waiting for your ✅ / 🕒 / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2027-01-01 01:30 · Workflow 01
• Did: no reel drafted this run: paused, 10 drafts are waiting for the owner (limit 10)
• Key findings: top trends: New Year travels around the world in 26 hours (rising), Ahsoka Season 2 trailer and release date (rising), California atmospheric river storms (rising)
• Next: waiting for your ✅ / 🕒 / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2027-01-01 00:01 · Workflow 01
• Did: no reel drafted this run: paused, 10 drafts are waiting for the owner (limit 10)
• Key findings: top trends: Why we celebrate New Year's Eve with fireworks and countdowns (rising), Bengals clinch AFC North in overtime (rising), Ahsoka Season 2 trailer (early)
• Next: waiting for your ✅ / 🕒 / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-31 18:01 · Workflow 01
• Did: no reel drafted this run: paused, 10 drafts are waiting for the owner (limit 10)
• Key findings: top trends: El Año Viejo: the New Year's Eve song (early), SZA - SOS Deluxe: LANA (early), Storm postpones the Rose Parade (rising)
• Next: waiting for your ✅ / 🕒 / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-31 13:35 · Workflow 01
• Did: no reel drafted this run: paused, 10 drafts are waiting for the owner (limit 10)
• Key findings: top trends: Spirit pre-teaser (Prabhas) (early), How the world welcomed 2027 (rising), El Año Viejo, the New Year's Eve song (early)
• Next: waiting for your ✅ / 🕒 / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-31 12:01 · Workflow 01
• Did: no reel drafted this run: paused, 10 drafts are waiting for the owner (limit 10)
• Key findings: top trends: Rose Parade postponed by weather for the first time (rising), New Year's Eve fireworks: why we celebrate this way (rising), GTA VI likeness lawsuit (early)
• Next: waiting for your ✅ / 🕒 / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-31 06:00 · Workflow 01
• Did: no reel drafted this run: paused, 10 drafts are waiting for the owner (limit 10)
• Key findings: top trends: Woolworths cyber-attack and A$1bn losses (rising), 2027 sky events: meteor showers, supermoons and eclipses (early), Rose Parade postponed by storm and California's powerful storms (rising)
• Next: waiting for your ✅ / 🕒 / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-31 01:00 · Workflow 01
• Did: no reel drafted this run: paused, 10 drafts are waiting for the owner (limit 10)
• Key findings: top trends: Rose Parade postponed by storm (rising), Avengers: Secret Wars teaser and Thor casting buzz (rising), Ahsoka Season 2 trailer (early)
• Next: waiting for your ✅ / 🕒 / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-31 00:01 · Workflow 01
• Did: no reel drafted this run: paused, 10 drafts are waiting for the owner (limit 10)
• Key findings: top trends: Twixmas: why the week between Christmas and New Year feels like a time warp (rising), Ahsoka Season 2 trailer and leaked promo (early), The Office and Parks and Recreation live crossover (early)
• Next: waiting for your ✅ / 🕒 / ❌ in Telegram
• Blocked: trend source problem: google_news: 429 Client Error: Too Many Requests for url: https://news.google.com/rss?hl=en-US&gl=US&ceid=US%3Aen
```

```
[Trend Scout + Writer] Finished — 2026-12-30 18:28 · Workflow 01
• Did: no reel drafted this run: paused, 10 drafts are waiting for the owner (limit 10)
• Key findings: top trends: Rose Parade postponed by storm (rising), Ahsoka Season 2 trailer (early), Magnus Carlsen chess championship win (early)
• Next: waiting for your ✅ / 🕒 / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-30 13:18 · Workflow 01
• Did: no reel drafted this run: paused, 10 drafts are waiting for the owner (limit 10)
• Key findings: top trends: Socialist fraternal kiss (early), Kering CEO 'milked like cows' remark about Gucci's top spenders (rising), Star Wars: Ahsoka Season 2 trailer and leaks (early)
• Next: waiting for your ✅ / 🕒 / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-30 12:01 · Workflow 01
• Did: no reel drafted this run: paused, 10 drafts are waiting for the owner (limit 10)
• Key findings: top trends: Kering CEO 'milked like cows' comment (rising), Ahsoka Season 2 trailer (early), Pacific storm hits California (rising)
• Next: waiting for your ✅ / 🕒 / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-30 06:01 · Workflow 01
• Did: no reel drafted this run: paused, 10 drafts are waiting for the owner (limit 10)
• Key findings: top trends: Atmospheric river storm hitting California (rising), Gemini code breach (rising), Fallout 4 secret ending discovered (early)
• Next: waiting for your ✅ / 🕒 / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-30 01:00 · Workflow 01
• Did: no reel drafted this run: paused, 10 drafts are waiting for the owner (limit 10)
• Key findings: top trends: Storm slams California and the West (rising), The weird week between Christmas and New Year's (early), Canceled CBS sitcom hits half a billion minutes streamed (early)
• Next: waiting for your ✅ / 🕒 / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-30 00:01 · Workflow 01
• Did: no reel drafted this run: paused, 10 drafts are waiting for the owner (limit 10)
• Key findings: top trends: Powerful Pacific storm hits California (rising), Avengers: Secret Wars / Doomsday teaser (rising), Google Gemini model code breach (rising)
• Next: waiting for your ✅ / 🕒 / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-29 18:01 · Workflow 01
• Did: no reel drafted this run: paused, 10 drafts are waiting for the owner (limit 10)
• Key findings: top trends: HBO Harry Potter series trailer (rising), Avengers: Doomsday / Secret Wars teaser (rising), Google Gemini model code breach (rising)
• Next: waiting for your ✅ / 🕒 / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-29 13:50 · Workflow 01
• Did: no reel drafted this run: paused, 10 drafts are waiting for the owner (limit 10)
• Key findings: top trends: HBO Harry Potter series trailer and record (rising), Avengers: Doomsday / Secret Wars teaser (rising), Scary Mario myths: real or fake? (early)
• Next: waiting for your ✅ / 🕒 / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-29 12:01 · Workflow 01
• Did: no reel drafted this run: paused, 10 drafts are waiting for the owner (limit 10)
• Key findings: top trends: HBO's Harry Potter series (rising), Beatrix Potter's secret career as a scientist (early), Scary Mario myths (early)
• Next: waiting for your ✅ / 🕒 / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-29 06:01 · Workflow 01
• Did: no reel drafted this run: paused, 10 drafts are waiting for the owner (limit 10)
• Key findings: top trends: HBO Harry Potter series trailer (rising), The dead week between Christmas and New Year (early), Pop-Tarts Bowl sprinkles helmets (early)
• Next: waiting for your ✅ / 🕒 / ❌ in Telegram
• Blocked: trend source problem: google_news: 429 Client Error: Too Many Requests for url: https://news.google.com/rss?hl=en-US&gl=US&ceid=US%3Aen
```

```
[Trend Scout + Writer] Finished — 2026-12-29 01:25 · Workflow 01
• Did: no reel drafted this run: paused, 10 drafts are waiting for the owner (limit 10)
• Key findings: top trends: HBO Harry Potter series trailer (rising), Atmospheric river storms hit the US West (rising), Avengers: Secret Wars teaser and Doomsday box office (early)
• Next: waiting for your ✅ / 🕒 / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-29 00:01 · Workflow 01
• Did: no reel drafted this run: paused, 10 drafts are waiting for the owner (limit 10)
• Key findings: top trends: Harry Potter TV series (rising), Ubisoft adds offline play (rising), Why we celebrate New Year's Eve (welcoming 2027) (rising)
• Next: waiting for your ✅ / 🕒 / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-28 18:01 · Workflow 01
• Did: no reel drafted this run: paused, 10 drafts are waiting for the owner (limit 10)
• Key findings: top trends: Harry Potter TV series record debut (rising), Salman Khan 'Monster' title glimpse (late), Sony takes down AI-generated Demon Slayer fan movie (early)
• Next: waiting for your ✅ / 🕒 / ❌ in Telegram
• Blocked: nothing
```

```
[Publisher] Finished — 2026-12-28 17:14 · Workflow 06
• Did: Run finished
• Key findings:
   – youtube: ✅ The Attention Index (@theattentionindex)
   – facebook: ✅ Page "The Attention Index"
   – instagram: ✅ @theattentionindexmedia
   – tiktok: ✅ "The Attention Index" (display name)
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-28 16:25 · Workflow 01
• Did: no reel drafted this run: paused, 10 drafts are waiting for the owner (limit 10)
• Key findings: top trends: Harry Potter TV series record debut (rising), The Onion Holiday Bowl (rising), 2027 space spectaculars: eclipses and more (early)
• Next: waiting for your ✅ / 🕒 / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-28 12:01 · Workflow 01
• Did: no reel drafted this run: paused, 10 drafts are waiting for the owner (limit 10)
• Key findings: top trends: Avengers: Doomsday post-credits and Secret Wars teaser (rising), Harry Potter TV series (early), Bing Crosby hits No. 1 on the US album chart after 69 years (early)
• Next: waiting for your ✅ / 🕒 / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-28 06:01 · Workflow 01
• Did: no reel drafted this run: paused, 10 drafts are waiting for the owner (limit 10)
• Key findings: top trends: HBO Harry Potter series cast (rising), Avengers: Doomsday / Secret Wars teaser characters (rising), Bomb cyclone and nor'easter threaten the East Coast (rising)
• Next: waiting for your ✅ / 🕒 / ❌ in Telegram
• Blocked: nothing
```

```
[Manager] Finished — 2026-12-28 03:24 · Workflow weekly review
• Did:
   – Weekly review of the team log
   – New lesson: If the model's reply is not valid JSON (JSONDecodeError), retry once and repair or skip that topic; don't fail the whole run. Report it as a skipped topic.
   – New lesson: While drafting is paused for waiting drafts, send at most one report per day (not every 6h run) and include the draft count and oldest draft age.
   – New lesson: If a metric is unavailable (reach '?'), say why (too new, unsupported, permission) and don't rank the post as weakest on missing data.
   – New lesson: The 'late' Zelda reel had the best Instagram reach this week (413) despite lesson 23. Judge stage rules against results over several weeks before tightening them.
   – Retired lesson #25 (Raw mistake; replaced by the clear JSON-retry rule.)
   – Retired lesson #24 (Covered by lesson 26 and the Dec 22/27 tap fixes.)
• Key findings:
   – The Publisher posted 6 reels (Santa, SpaceX, Zelda, OpenAI wedding, Ahsoka, Christmas classic) to 2-4 platforms each, and Instagram retries and the lost-tap fixes worked. YouTube's invalid_grant on Dec 21 was cleared by Dec 23. Drafting was paused most of the week (28 drafts waiting on Dec 23, 10-11 since), so the Writer made only about 11 drafts. Approval rate and rejection reasons can't be computed because the reports give no skip or ❌ counts. Facebook insights still fail on permissions, and Google News 429 recurred in about 8 runs. Instagram reached only 413 at best (the Zelda reel) with +0 followers, and no prior-week numbers were given to compare. The Claude · Manager role filed 0 reports this week apart from this review.
   – Trend Scout + Writer: Pause and daily-cap logic works, but 4 near-identical 'paused' reports a day are noise. One Workflow 01 run (Dec 26 00:01) crashed on a JSONDecodeError and the next run recovered.
   – Publisher: Handled the Instagram ProcessingFailedError with retries and posted all 6 approved reels. Connection reset (Dec 22) and missing taps (Dec 26-27) were dealt with.
   – Insights: Instagram numbers arrived, but the weakest post shows reach '?', which is unexplained. Facebook insights failed again on #10 pages_read_user_content, and the report should name that cause.
   – Claude (engineer): Fixes were quick and well documented (taps, retries, pause). Next, make Google News reuse its last good result, since lesson 13 isn't holding.
   – Waiting for your OK (in decisions.md): Workflow 01: when paused, post one daily reminder instead of per-run reports. Consider cutting runs from every 6h to 2-3 a day while the cap is 2. / Workflow 01: cache the last good Google News result on disk and fetch it once per run, so the 429 stops showing as a blocker. / Workflow 07: add pages_read_user_content (or Page Public Content Access) to the System User token and regenerate it for Facebook insights. / Workflow 01: make Writer JSON parsing tolerant (retry once, then skip the topic).
• Next:
   – Owner: clear or approve the 10 waiting drafts so drafting resumes, and tell us skip/❌ reasons so the approval rate can be tracked.
   – Owner: check why Telegram taps were missed Dec 26-27 and confirm the new tap logging works.
   – Owner: add the Facebook permission and regenerate FB_PAGE_TOKEN.
   – Check TikTok inbox-mode uploads actually reach the owner.
   – Compare Instagram reach and followers with this week's baseline (best reach 413, +0 followers).
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-28 01:17 · Workflow 01
• Did: no reel drafted this run: paused, 10 drafts are waiting for the owner (limit 10)
• Key findings: top trends: Harry Potter HBO series (rising), Avengers: Doomsday box office and Secret Wars teaser (rising), Werwulf box office debut (rising)
• Next: waiting for your ✅ / 🕒 / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-28 00:01 · Workflow 01
• Did: no reel drafted this run: paused, 10 drafts are waiting for the owner (limit 10)
• Key findings: top trends: Avengers: Doomsday box office and Secret Wars (rising), HBO Harry Potter TV series (rising), Werwulf (Robert Eggers) (rising)
• Next: waiting for your ✅ / 🕒 / ❌ in Telegram
• Blocked: nothing
```

```
[Insights] Finished — 2026-12-27 23:25 · Workflow 07
• Did: read this week's Instagram/Facebook numbers (since 2026-12-21)
• Key findings:
   – Instagram @theattentionindexmedia: 6 posts this week, 0 followers (+0 vs last week)
   – Instagram best: "Nintendo's first live-action Zelda trailer is out, and the movie lands April 30," — reach 413, views 447, likes 4, comments 0 https://www.instagram.com/reel/DhY0CkwojTs/
   – Instagram weakest: "SpaceX reportedly just pulled off its first double catch of Starship, a big step" — reach ?, views ?, likes 0, comments 0 https://www.instagram.com/reel/DhWcPlfRo89/
• Next: the weekly manager review turns these into lessons for the next videos
• Blocked: Facebook insights failed: (#10) This endpoint requires the 'pages_read_user_content' permission or the 'Page Public Content Access' feature. Refer to https://developers.facebook.com/docs/apps/review/login-permissions#manage-pa
```

```
[Trend Scout + Writer] Finished — 2026-12-27 18:01 · Workflow 01
• Did: no reel drafted this run: paused, 10 drafts are waiting for the owner (limit 10)
• Key findings: top trends: Harry Potter HBO series premiere (rising), Why it's called Boxing Day (early), Bomb cyclone / nor'easter on the East Coast (rising)
• Next: waiting for your ✅ / 🕒 / ❌ in Telegram
• Blocked: nothing
```

```
[Trend Scout + Writer] Finished — 2026-12-27 15:56 · Workflow 01
• Did: no reel drafted this run: paused, 10 drafts are waiting for the owner (limit 10)
• Key findings: top trends: Why is it called Boxing Day? (rising), Harry Potter HBO series (rising), Avengers: Doomsday box office and Secret Wars teaser (rising)
• Next: waiting for your ✅ / 🕒 / ❌ in Telegram
• Blocked: nothing
```

