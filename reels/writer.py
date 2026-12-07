"""Turns a ranked trend into a reel script grounded in real source text."""
import requests

from . import llm

UA = {"User-Agent": "reels-agent/1.0"}


def gather_context(trend: dict) -> str:
    parts = []
    for s in trend["signals"][:6]:
        line = f"- [{s['source']}] {s['title']}"
        if s.get("context"):
            line += f" — {s['context']}"
        if s["source"] == "wikipedia":
            title = s["url"].rsplit("/", 1)[-1]
            try:
                summ = requests.get(f"https://en.wikipedia.org/api/rest_v1/page/summary/{title}",
                                    headers=UA, timeout=20).json()
                line += f"\n  Wikipedia summary: {summ.get('extract', '')[:1200]}"
            except Exception:
                pass
        parts.append(line)
    return "\n".join(parts)


SCRIPT_PROMPT = """Write a {seconds}-second faceless short-form video (Reels / TikTok / Shorts) about a trend
that is just starting to take off.

TOPIC: {topic}
ANGLE: {angle}

SOURCE MATERIAL (only state facts that appear here; if something is uncertain, say "reportedly"
or leave it out — never invent numbers, quotes or dates):
{context}

WHAT HAS WORKED ON OUR CHANNELS SO FAR:
{learnings}

Style:
- First line is a scroll-stopping hook under 12 words (a question, a surprising fact, or "Everyone's
  suddenly talking about X — here's why").
- Short punchy sentences, ~{words} words total, conversational, no filler, no "in this video".
- End with a curiosity loop or a question that invites comments.
- 5-8 scenes. Each scene gets a stock-footage search query (2-4 plain English words describing
  something filmable, e.g. "city skyline night", "scientist microscope" — no names of real people,
  brands or logos).

Return JSON only:
{{
  "title": "internal title",
  "scenes": [{{"text": "narration for this scene", "broll": "stock footage query"}}],
  "caption": "post caption, 1-2 sentences + a question",
  "hashtags": ["5-8 tags without #"],
  "youtube_title": "under 70 chars",
  "fact_check": ["each factual claim in the script, so the reviewer can verify it quickly"]
}}"""


def write_script(trend: dict, cfg: dict, learnings: str) -> dict:
    secs = cfg["reel"]["target_seconds"]
    script = llm.ask_json(SCRIPT_PROMPT.format(
        seconds=secs, words=int(secs * 2.6), topic=trend["topic"], angle=trend["angle"],
        context=gather_context(trend), learnings=learnings or "No data yet — use strong hooks."), cfg)
    script["narration"] = " ".join(s["text"].strip() for s in script["scenes"])
    return script
