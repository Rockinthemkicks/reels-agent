"""Trend radar: collects signals, tracks them over time, and scores how
EARLY a trend is (growing fast but not yet huge).

The "early" logic:
  * growth  – how fast attention is accelerating (spike vs. its own baseline,
              or vs. the last time we saw it)
  * spread  – how many independent sources are picking it up
  * fresh   – first seen recently
  * saturation penalty – it's already massive, so we're late
"""
import math
import re
import statistics
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta, timezone

import requests

from . import llm, state
from .config import secret

UA = {"User-Agent": "reels-agent/1.0 (trend research)"}


@dataclass
class Signal:
    source: str
    title: str
    url: str = ""
    volume: float = 0.0          # views / traffic / upvotes
    growth: float = 1.0          # >1 means accelerating
    age_hours: float | None = None
    context: str = ""            # short description for the writer
    extra: dict = field(default_factory=dict)


def _key(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", title.lower()).strip()


# ── Sources ──────────────────────────────────────────────────────────

WIKI_SKIP = ("Main_Page", "Special:", "Wikipedia:", "File:", "Portal:", "Help:", "Talk:", "Category:", "Template:")


def wikipedia_signals(cfg) -> list[Signal]:
    """Articles whose views just spiked vs. their own 7-day median."""
    day = datetime.now(timezone.utc) - timedelta(days=1)
    url = (f"https://wikimedia.org/api/rest_v1/metrics/pageviews/top/en.wikipedia/all-access/"
           f"{day:%Y/%m/%d}")
    r = requests.get(url, headers=UA, timeout=30)
    if r.status_code == 404:  # yesterday not published yet
        day -= timedelta(days=1)
        r = requests.get(url.rsplit("/", 3)[0] + f"/{day:%Y/%m/%d}", headers=UA, timeout=30)
    r.raise_for_status()
    articles = [a for a in r.json()["items"][0]["articles"]
                if not a["article"].startswith(WIKI_SKIP)][:120]

    out = []
    start = (day - timedelta(days=8)).strftime("%Y%m%d")
    end = day.strftime("%Y%m%d")
    for a in articles:
        name = a["article"]
        try:
            h = requests.get(
                "https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/"
                f"all-access/user/{requests.utils.quote(name, safe='')}/daily/{start}/{end}",
                headers=UA, timeout=20).json()["items"]
        except Exception:
            continue
        views = [i["views"] for i in h]
        if len(views) < 4:
            continue
        baseline = max(statistics.median(views[:-1]), 200)
        growth = views[-1] / baseline
        if growth < 2.5:  # steady-state popular pages aren't trends
            continue
        out.append(Signal("wikipedia", name.replace("_", " "),
                          f"https://en.wikipedia.org/wiki/{name}", views[-1], growth))
    return out


def google_trends_signals(cfg) -> list[Signal]:
    r = requests.get(f"https://trends.google.com/trending/rss?geo={cfg['region']}", headers=UA, timeout=30)
    r.raise_for_status()
    ns = {"ht": "https://trends.google.com/trending/rss"}
    out = []
    for item in ET.fromstring(r.content).iter("item"):
        title = item.findtext("title", "")
        traffic = item.findtext("ht:approx_traffic", "0", ns)
        vol = float(re.sub(r"[^\d]", "", traffic) or 0)
        news = [n.findtext("ht:news_item_title", "", ns) for n in item.findall("ht:news_item", ns)]
        out.append(Signal("google_trends", title, item.findtext("ht:news_item_url", "", ns) or "",
                          vol, 1.0, context=" | ".join(n for n in news if n)[:400]))
    return out


def youtube_signals(cfg) -> list[Signal]:
    key = secret("YOUTUBE_API_KEY")
    if not key:
        return []
    r = requests.get("https://www.googleapis.com/youtube/v3/videos", params={
        "part": "snippet,statistics", "chart": "mostPopular", "regionCode": cfg["region"],
        "maxResults": 50, "key": key}, timeout=30)
    r.raise_for_status()
    out = []
    now = datetime.now(timezone.utc)
    for v in r.json().get("items", []):
        pub = datetime.fromisoformat(v["snippet"]["publishedAt"].replace("Z", "+00:00"))
        age = max((now - pub).total_seconds() / 3600, 1)
        views = float(v["statistics"].get("viewCount", 0))
        if age > 168:  # trending list is mostly 1-7 day old videos
            continue
        # views/hour relative to 20k/h ≈ "normal trending" pace
        out.append(Signal("youtube", v["snippet"]["title"], f"https://youtu.be/{v['id']}",
                          views, max(views / age / 20000, 0.5), age,
                          context=v["snippet"].get("description", "")[:300]))
    return out


def bluesky_signals(cfg) -> list[Signal]:
    """Bluesky's public trending topics (free, no key). Hot topics count as accelerating."""
    base = "https://public.api.bsky.app/xrpc/app.bsky.unspecced."
    r = requests.get(base + "getTrends", params={"limit": 25}, headers=UA, timeout=30)
    if r.ok and r.json().get("trends"):
        now = datetime.now(timezone.utc)
        out = []
        for t in r.json()["trends"]:
            age = None
            if t.get("startedAt"):
                try:
                    started = datetime.fromisoformat(t["startedAt"].replace("Z", "+00:00"))
                    age = max((now - started).total_seconds() / 3600, 0.25)
                except ValueError:
                    pass
            posts = float(t.get("postCount") or 0)
            hot = t.get("status") == "hot"
            # posts/hour relative to ~500/h, floored so new hot topics still count as rising
            pace = posts / age / 500 if age else 1.0
            growth = max(pace, 2.0 if hot else 1.0)
            out.append(Signal("bluesky", t.get("displayName") or t.get("topic", ""),
                              "https://bsky.app" + t.get("link", ""), posts, growth, age,
                              context=f"Bluesky trend ({t.get('category') or 'general'}"
                                      f"{', hot' if hot else ''})"))
        return out
    # older endpoint: topic names only
    r = requests.get(base + "getTrendingTopics", params={"limit": 25}, headers=UA, timeout=30)
    r.raise_for_status()
    return [Signal("bluesky", t.get("displayName") or t["topic"], "https://bsky.app" + t.get("link", ""),
                   0, 1.5, context=t.get("description") or "Bluesky trending topic")
            for t in r.json().get("topics", [])]


def google_news_signals(cfg) -> list[Signal]:
    """Google News top stories (free RSS). Fresh stories confirm a trend from a second source."""
    region = cfg["region"]
    r = requests.get("https://news.google.com/rss", headers=UA, timeout=30,
                     params={"hl": f"en-{region}", "gl": region, "ceid": f"{region}:en"})
    r.raise_for_status()
    now = datetime.now(timezone.utc)
    out = []
    for item in ET.fromstring(r.content).iter("item"):
        title = item.findtext("title", "")
        src = item.findtext("source", "")
        if src and title.endswith(" - " + src):
            title = title[: -len(src) - 3]
        age = None
        try:
            age = max((now - parsedate_to_datetime(item.findtext("pubDate", ""))).total_seconds() / 3600, 0.25)
        except (TypeError, ValueError):
            pass
        if age is not None and age > 48:
            continue
        # newer stories get a small boost; volume unknown
        growth = 1.5 if age is not None and age < 6 else 1.0
        out.append(Signal("google_news", title, item.findtext("link", ""), 0, growth, age,
                          context=f"Google News top story ({src or 'news'})"))
    return out


class SourceDown(Exception):
    """A source that is known not to work right now (reported once as a finding, not as a blocker)."""


def reddit_signals(cfg) -> list[Signal]:
    headers = dict(UA)
    base = "https://www.reddit.com"
    cid, csec = secret("REDDIT_CLIENT_ID"), secret("REDDIT_CLIENT_SECRET")
    if cid and csec:
        tok = requests.post("https://www.reddit.com/api/v1/access_token", auth=(cid, csec),
                            data={"grant_type": "client_credentials"}, headers=UA, timeout=20).json()
        headers["Authorization"] = f"bearer {tok['access_token']}"
        base = "https://oauth.reddit.com"
    r = requests.get(f"{base}/r/all/rising", params={"limit": 75}, headers=headers, timeout=30)
    if r.status_code in (401, 403, 429):
        # Reddit blocks GitHub's servers unless the app signs in (approved 2026-12-09: report once, don't block).
        raise SourceDown("Reddit is blocking us" + ("" if cid else
                         " (add REDDIT_CLIENT_ID/REDDIT_CLIENT_SECRET to make it work)"))
    r.raise_for_status()
    now = datetime.now(timezone.utc).timestamp()
    out = []
    for c in r.json()["data"]["children"]:
        p = c["data"]
        if p.get("over_18"):
            continue
        age = max((now - p["created_utc"]) / 3600, 0.25)
        score = p.get("score", 0) + 2 * p.get("num_comments", 0)
        out.append(Signal("reddit", p["title"], "https://reddit.com" + p["permalink"],
                          score, max(score / age / 300, 0.5), age,
                          context=f"r/{p['subreddit']}: {p.get('selftext', '')[:250]}"))
    return out


SOURCES = {
    "wikipedia": wikipedia_signals,
    "google_trends": google_trends_signals,
    "youtube": youtube_signals,
    "bluesky": bluesky_signals,
    "google_news": google_news_signals,
    "reddit": reddit_signals,   # off by default: Reddit now requires approved API access
}


def collect(cfg) -> tuple[list[Signal], list[str]]:
    signals, errors, down = [], [], []
    for name, fn in SOURCES.items():
        if not cfg["trend_sources"].get(name):
            continue
        try:
            got = fn(cfg)
            print(f"[trends] {name}: {len(got)} signals")
            signals += got
        except SourceDown as e:  # known-down source: one quiet line, not a blocker
            down.append(name)
            print(f"[trends] {name} down: {e}")
            print(f"[report] finding: source down: {name}: {e}")
        except Exception as e:  # one broken source shouldn't stop the run
            errors.append(f"{name}: {e}")
            print(f"[trends] {name} failed: {e}")
    return signals, errors


# ── History (lets us measure growth between runs) ─────────────────────

def update_history(signals: list[Signal]) -> dict:
    hist = state.load("trend_history", {})
    now = state.now_iso()
    for s in signals:
        k = f"{s.source}:{_key(s.title)}"
        h = hist.setdefault(k, {"title": s.title, "first_seen": now, "obs": []})
        if h["obs"]:
            prev = h["obs"][-1]["volume"]
            if prev > 0 and s.volume > 0:
                s.growth = max(s.growth, s.volume / prev)
        h["obs"] = (h["obs"] + [{"t": now, "volume": s.volume}])[-12:]
        s.extra["first_seen"] = h["first_seen"]
    cutoff = (datetime.now(timezone.utc) - timedelta(days=10)).isoformat()
    hist = {k: v for k, v in hist.items() if v["obs"][-1]["t"] > cutoff}
    state.save("trend_history", hist)
    return hist


# ── Ranking ────────────────────────────────────────────────────────────

CLUSTER_PROMPT = """You are a trend scout for a short-form video channel (Reels/TikTok/Shorts).
Below are raw signals from several sources. Group signals that are about the SAME story/topic.
For each group decide if it would make a great 30-45 second faceless explainer reel
("what's going on with X", surprising facts, "why everyone is talking about X").

Rules:
- safe=false for: tragedies, deaths, violence, crime victims, partisan politics, medical advice,
  sexual content, anything about minors, rumours about private people, or betting/financial tips.
- reel_potential 0-10: curiosity, broad appeal, can be shown with generic stock footage,
  enough facts in the signals to explain it accurately.
- Only include groups with reel_potential >= 5.
- kind: "release" for a film, TV show, game or album release/trailer/premiere; "oddity" for an
  obscure or surprising subject that isn't breaking news (an old concept, animal, place, fact or
  internet curiosity); "news" for a fresh event or announcement; "other" for anything else.

Return JSON only:
[{{"topic": "short name", "signal_ids": [ids], "angle": "the hook/angle for the reel",
   "reel_potential": 0-10, "safe": true/false, "kind": "release|oddity|news|other",
   "why": "one sentence"}}]

Signals (id | source | title | volume | growth | context):
{signals}"""


def rank(signals: list[Signal], cfg: dict, made_topics: list[str]) -> list[dict]:
    blocked = [w.lower() for w in cfg.get("blocked_keywords", [])]
    pool = [s for s in signals if not any(re.search(rf"\b{re.escape(b)}\b", s.title.lower()) for b in blocked)]
    pool.sort(key=lambda s: s.growth, reverse=True)
    pool = pool[:90]
    if not pool:
        return []
    lines = "\n".join(
        f"{i} | {s.source} | {s.title} | {int(s.volume)} | {s.growth:.1f} | {s.context[:160]}"
        for i, s in enumerate(pool))
    groups = llm.ask_json(CLUSTER_PROMPT.format(signals=lines), cfg)

    sc = cfg["scoring"]
    made = {_key(t) for t in made_topics}
    ranked = []
    for g in groups:
        if not g.get("safe") or _key(g["topic"]) in made:
            continue
        members = [pool[i] for i in g.get("signal_ids", []) if isinstance(i, int) and i < len(pool)]
        if not members:
            continue
        sources = {m.source for m in members}
        growth = max(m.growth for m in members)
        saturated = any(
            (m.source == "youtube" and m.volume > sc["saturation_youtube_views"]) or
            (m.source == "google_trends" and m.volume > sc["saturation_google_traffic"])
            for m in members)
        score = (g["reel_potential"] / 10) \
            * (1 + math.log2(1 + min(growth, 30))) \
            * (1 + sc["cross_source_bonus"] * (len(sources) - 1)) \
            * (sc["saturated_penalty"] if saturated else 1.0)
        ranked.append({
            "topic": g["topic"], "angle": g.get("angle", ""), "why": g.get("why", ""),
            "kind": g.get("kind", "other") if g.get("kind") in ("release", "oddity", "news") else "other",
            "score": round(score, 2), "growth": round(growth, 1), "sources": sorted(sources),
            "stage": "late" if saturated else ("early" if len(sources) == 1 else "rising"),
            "signals": [asdict(m) for m in members],
        })
    ranked.sort(key=lambda t: t["score"], reverse=True)
    return ranked
