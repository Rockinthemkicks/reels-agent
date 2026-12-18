"""Turns a ranked trend into a reel script grounded in real source text."""
import requests

from . import formats, llm

UA = {"User-Agent": "reels-agent/1.0"}


def gather_context(trend: dict, max_signals: int = 6, wiki_chars: int = 1200) -> str:
    parts = []
    for s in trend.get("signals", [])[:max_signals]:
        line = f"- [{s['source']}] {s['title']}"
        if s.get("context"):
            line += f" — {s['context']}"
        if s.get("source") == "wikipedia" and s.get("url"):
            title = s["url"].rsplit("/", 1)[-1]
            try:
                summ = requests.get(f"https://en.wikipedia.org/api/rest_v1/page/summary/{title}",
                                    headers=UA, timeout=20).json()
                line += f"\n  Wikipedia summary: {summ.get('extract', '')[:wiki_chars]}"
            except Exception:
                pass
        parts.append(line)
    return "\n".join(parts)


SCRIPT_PROMPT = """Write a {seconds}-second faceless short-form video (Reels / TikTok / Shorts) for the channel
The Attention Index, in its series "{series}".

TOPIC: {topic}
ANGLE: {angle}{whats_new}

SOURCE MATERIAL (only state facts that appear here; if something is uncertain, say "reportedly"
or leave it out — never invent numbers, quotes or dates):
{context}

RADAR NUMBERS (the only numbers you may use about how fast it is trending):
{radar}

SERIES BEAT SHEET — follow these beats in order, one or more scenes per beat:
{beats}
Hook template for this series: "{hook}"

WHAT HAS WORKED ON OUR CHANNELS SO FAR:
{learnings}

VOICE — sound like a sharp friend telling you something cool, not an AI narrator:
- Contractions, plain words, one specific detail per line (a name, a number, a place) instead of
  general statements. Vary sentence length; a 3-word line now and then hits hard.
- Never use these: "here's why", "here's the thing", "let's dive in", "buckle up", "you won't believe",
  "game-changer", "in today's world", "tell me below", "let me know in the comments", "the internet
  is buzzing", "it's not just", "but here's the twist", "mind-blowing", "fascinating", "delve",
  "landscape", "testament", "whether you're".
- The hook template is a direction, not wording: write a fresh hook in its spirit.
- Don't reuse any of these recent openers or closers:
{recent_lines}

Style:
- First line is the hook, under 12 words.
- Short punchy sentences, ~{words} words total, conversational, no filler, no "in this video".
- Don't say the series name in the narration (it is shown on screen).
- 5-8 scenes.
- Each scene gets "broll": 2-3 DIFFERENT stock-footage searches (2-4 plain English words each,
  concrete and filmable, matching what that line says — e.g. ["frozen lake aerial", "ice cracking
  closeup"]; no names of real people, brands or logos). The editor cuts between them every ~2 seconds.
- Where a scene names a real place, object, animal, building, artwork, event or idea that has an English
  Wikipedia article, set "image" to that article's exact title so a real photo of it can be shown.
  Never for a person, a film, show, game or fictional character. Otherwise "image": "".

Return JSON only:
{{
  "title": "internal title",
  "scenes": [{{"text": "narration for this scene", "broll": ["search 1", "search 2"], "image": ""}}],
  "caption": "post caption, 1-2 sentences + a question",
  "hashtags": ["5-8 tags without #"],
  "youtube_title": "under 70 chars",
  "fact_check": ["each factual claim in the script, so the reviewer can verify it quickly"]
}}"""


ROUNDUP_PROMPT = """Write a {seconds}-second faceless short-form video (Reels / TikTok / Shorts) for the channel
The Attention Index, in its series "{series}": a quick roundup of {n} trending topics.

TOPICS, with their source material (only state facts that appear here; if something is uncertain,
say "reportedly" or leave it out — never invent numbers, quotes or dates):
{topics}

SERIES BEAT SHEET — follow these beats in order:
{beats}
Hook template for this series: "{hook}"

WHAT HAS WORKED ON OUR CHANNELS SO FAR:
{learnings}

VOICE — sound like a sharp friend telling you something cool, not an AI narrator:
- Contractions, plain words, one specific detail per line (a name, a number, a place) instead of
  general statements. Vary sentence length; a 3-word line now and then hits hard.
- Never use these: "here's why", "here's the thing", "let's dive in", "buckle up", "you won't believe",
  "game-changer", "in today's world", "tell me below", "let me know in the comments", "the internet
  is buzzing", "it's not just", "but here's the twist", "mind-blowing", "fascinating", "delve",
  "landscape", "testament", "whether you're".
- The hook template is a direction, not wording: write a fresh hook in its spirit.
- Don't reuse any of these recent openers or closers:
{recent_lines}

Style:
- First line is the hook, under 12 words.
- Short punchy sentences, ~{words} words total, conversational, no filler.
- Don't say the series name in the narration (it is shown on screen).
- One or two scenes per topic, plus a hook scene and a closing scene.
- Each scene gets "broll": 2-3 DIFFERENT stock-footage searches (2-4 plain English words each,
  concrete and filmable, matching what that line says — e.g. ["frozen lake aerial", "ice cracking
  closeup"]; no names of real people, brands or logos). The editor cuts between them every ~2 seconds.
- Where a scene names a real place, object, animal, building, artwork, event or idea that has an English
  Wikipedia article, set "image" to that article's exact title so a real photo of it can be shown.
  Never for a person, a film, show, game or fictional character. Otherwise "image": "".

Return JSON only:
{{
  "title": "internal title",
  "scenes": [{{"text": "narration for this scene", "broll": ["search 1", "search 2"], "image": ""}}],
  "caption": "post caption naming the topics in 1-2 sentences + a question",
  "hashtags": ["5-8 tags without #"],
  "youtube_title": "under 70 chars",
  "fact_check": ["each factual claim in the script, so the reviewer can verify it quickly"]
}}"""


def radar_numbers(trend: dict) -> str:
    lines = [f"- Confirmed by {len(trend.get('sources', []))} source(s): {', '.join(trend.get('sources', []))}"]
    for s in trend.get("signals", []):
        if s.get("source") == "wikipedia" and s.get("growth", 0) >= 2:
            lines.append(f"- Wikipedia page \"{s['title']}\": {int(s.get('volume', 0)):,} views in the latest day, "
                         f"{s['growth']:.1f}x its normal daily views")
    return "\n".join(lines)


def _format_bits(fmt_key: str, cfg: dict) -> dict:
    f = formats.FORMATS[fmt_key]
    secs = min(f["seconds"], cfg["reel"].get("max_seconds", 50))
    return {"series": f["name"], "hook": f["hook"], "seconds": secs, "words": int(secs * 2.6),
            "beats": "\n".join(f"{i}. {b}" for i, b in enumerate(f["beats"], 1))}


def recent_lines(drafts: dict | None, n: int = 12) -> str:
    """Openers and closers of the latest drafts, so new scripts don't repeat them."""
    out = []
    for d in sorted((drafts or {}).values(), key=lambda d: d.get("created", ""))[-n:]:
        sc = d.get("script", {}).get("scenes") or []
        if sc:
            out.append(f'- "{sc[0]["text"]}" … "{sc[-1]["text"]}"')
    return "\n".join(out) or "- (none yet)"


def write_script(trend: dict, cfg: dict, learnings: str, fmt_key: str = "why_everyone",
                 drafts: dict | None = None) -> dict:
    bits = _format_bits(fmt_key, cfg)
    bits["recent_lines"] = recent_lines(drafts)
    whats_new = f"\nWHAT'S NEW SINCE WE LAST COVERED IT: {trend['whats_new']}" if trend.get("whats_new") else ""
    script = llm.ask_json(SCRIPT_PROMPT.format(
        topic=trend["topic"], angle=trend["angle"], whats_new=whats_new,
        context=gather_context(trend), radar=radar_numbers(trend),
        learnings=learnings or "No data yet — use strong hooks.", **bits), cfg)
    script["narration"] = " ".join(s["text"].strip() for s in script["scenes"])
    return script


def write_roundup(topics: list[dict], cfg: dict, learnings: str, fmt_key: str,
                  drafts: dict | None = None) -> dict:
    """topics are in countdown order for The Week's Index (last = number one)."""
    bits = _format_bits(fmt_key, cfg)
    bits["recent_lines"] = recent_lines(drafts)
    blocks = []
    for i, t in enumerate(topics, 1):
        blocks.append(f"[{i}] {t['topic']} — {t.get('angle', '')}\n{gather_context(t, max_signals=3, wiki_chars=500)}")
    script = llm.ask_json(ROUNDUP_PROMPT.format(
        n=len(topics), topics="\n\n".join(blocks),
        learnings=learnings or "No data yet — use strong hooks.", **bits), cfg)
    script["narration"] = " ".join(s["text"].strip() for s in script["scenes"])
    return script
