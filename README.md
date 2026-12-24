# Reels Agent

An AI agent that watches the internet for trends **while they're still small**, writes a short
faceless explainer reel about the best one, voices it, cuts it to stock footage with animated
captions, and sends it to you on Telegram. Tap **✅ Post everywhere** and it goes to
YouTube Shorts, Facebook Reels, Instagram Reels and TikTok. Tap **❌ Not for me** and it
learns to avoid topics like that; tap **🕒 Outdated** to clear a good topic that simply got old.

```
every 6h ─► Trend radar ─► score "how early" ─► Claude writes script ─► ElevenLabs voice
                                                                              │
Telegram ◄── draft + fact-check list ◄── ffmpeg render ◄── Pixabay B-roll ◄────┘
   │ ✅
   └─► hourly: post to YouTube · Facebook · Instagram · TikTok ─► views feed back into next scripts
```

## How it spots trends early

It pulls from five free sources and remembers every topic between runs (`state/trend_history.json`):

| Source | Early signal it looks for |
|---|---|
| Wikipedia page views | Article views suddenly 2.5×+ above its own 7-day normal |
| Google Trends (RSS) | New searches appearing before traffic gets big |
| Bluesky trending topics | Topics Bluesky marks as trending or hot, with posts per hour |
| Google News top stories | Fresh stories (under 48h) that confirm a trend from a second source |
| YouTube trending | Videos < 72h old with unusually high views per hour |

Claude groups signals about the same story, rejects unsafe topics (tragedies, politics, crime,
medical, minors), and rates reel potential. The score rewards **fast growth**, **several sources
confirming it**, and penalises topics that are **already huge** (you'd be late). Every run sends
you a 📡 *Trend radar* message with the top topics, marked `early`, `rising` or `late`.

Honest expectation: no tool can guarantee virality. This gets you onto rising topics hours to a
day before the crowd; the hook and your posting consistency still do most of the work.

## Setup (≈1 hour, once)

### 1. Create the repo
Make a new GitHub repo (e.g. `reels-agent`) and upload these files. Then
**Settings → Actions → General → Workflow permissions → Read and write**.

### 2. Add secrets
**Settings → Secrets and variables → Actions → New repository secret**

| Secret | Where to get it |
|---|---|
| `ANTHROPIC_API_KEY` | console.anthropic.com |
| `ELEVENLABS_API_KEY`, `ELEVENLABS_VOICE_ID` | elevenlabs.io → Profile → API key; voice ID from the Voices page |
| `PIXABAY_API_KEY` | pixabay.com/api/docs (free; sign in, your key is shown in the "Parameters" section). Pexels also works if you already have a key. |
| `TELEGRAM_BOT_TOKEN` | @BotFather → `/newbot`. **Use a new bot, not your trading bot.** |
| `TELEGRAM_CHAT_ID` | Message your new bot, then open `https://api.telegram.org/bot<TOKEN>/getUpdates` and copy `chat.id` |
| `YOUTUBE_API_KEY` | Google Cloud console → APIs → YouTube Data API v3 → Credentials → API key (for trend data + stats) |
| `REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET` | Not needed. Reddit is off by default because new API access needs Reddit's approval (Responsible Builder Policy). If Reddit ever approves an app, add these and set `reddit: true`. |

At this point you can already run it: **Actions → Trend radar + make reels → Run workflow**.
You'll get the radar and draft reels in Telegram. Posting needs step 3.

### 3. Connect the platforms (each is optional — turn off any in `config.yaml`)

**YouTube** — In the same Google Cloud project, create an OAuth client (type *Desktop app*),
then on your computer run `python scripts/get_tokens.py youtube` and sign in with the channel
account. Add `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`.
⚠️ Google locks API uploads from **unverified** apps to *private*. Either submit the app for
YouTube API audit, or keep the OAuth consent screen in "Testing" and flip videos to public
yourself until it's approved. Also: in Testing mode refresh tokens expire after 7 days —
publish the consent screen to "In production" (you can still skip verification for your own use).

**Facebook + Instagram** — You need a Facebook **Page**, and an Instagram **Business/Creator**
account linked to it.
1. developers.facebook.com → Create app (type *Business*) → add *Instagram Graph API* and *Facebook Login*.
2. Graph API Explorer → select your app → permissions `pages_show_list, pages_read_engagement,
   pages_manage_posts, instagram_basic, instagram_content_publish, business_management`
   → Generate token → exchange for a long-lived token → call `/me/accounts` and copy your Page's
   `access_token` (this Page token doesn't expire) and `id`.
3. Call `/{page-id}?fields=instagram_business_account` to get the Instagram user ID.
4. Add `FB_PAGE_ID`, `FB_PAGE_TOKEN`, `IG_USER_ID`.

**TikTok** — developers.tiktok.com → create an app → add *Login Kit* + *Content Posting API*
→ register a redirect URI (any https page you own, e.g. your GitHub Pages URL). Run
`python scripts/get_tokens.py tiktok`, add `TIKTOK_CLIENT_KEY`, `TIKTOK_CLIENT_SECRET`,
`TIKTOK_REFRESH_TOKEN`.
By default (`tiktok_mode: inbox`) the reel lands in your TikTok inbox/drafts and you tap post
in the app — this works **without** TikTok's app review. After TikTok approves your app you can
switch to `direct`. (TikTok refresh tokens last a year; rerun the script when it expires.)

## Daily use
- 📡 Radar arrives every 6 hours; drafts arrive with it (max 2/day — change in `config.yaml`).
- Read the **fact-check list** under each draft, then tap ✅, 🕒 (outdated, no lesson learned) or ❌ (avoid topics like this).
- Approved reels post within the hour, or immediately if you hit **Run workflow** on
  *Post approved reels* (works from the GitHub mobile app).
- The agent pulls YouTube view counts for everything it posted and tells the scriptwriter which
  hooks won and lost, plus which topics you skipped.

## Tuning (`config.yaml`)
`max_reels_per_day`, `min_trend_score`, `blocked_keywords`, `reel.target_seconds`, voice speed,
caption size/colour, which platforms to post to, and AI-content labelling (on by default —
YouTube and TikTok expect realistic AI content to be labelled).

## Costs (rough, per reel)
Claude ≈ $0.05 · ElevenLabs ≈ 600 characters of credits · Pixabay free · GitHub Actions fits in the
free 2,000 min/month for a private repo (≈ 1,200 min used).

## Files
```
make_reels.py          radar → script → voice → footage → render → Telegram
process_approvals.py   reads your taps, posts to platforms
reels/trends.py        trend sources + "how early" scoring
reels/writer.py        Claude script writer (grounded in source text)
reels/voice.py         ElevenLabs with word timings
reels/visuals.py       Pixabay/Pexels stock footage
reels/render.py        ffmpeg assembly + animated captions
reels/review.py        Telegram approve/skip
reels/publish.py       YouTube / Facebook / Instagram / TikTok uploaders
reels/learn.py         performance feedback loop
state/                 memory between runs (committed automatically)
```
