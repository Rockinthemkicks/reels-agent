"""The Attention Index's five repeatable formats (approved by the owner 2026-12-18).

Each topic gets one format, picked by fixed rules in order (see choose_format). The writer uses the
format's beat sheet, the renderer shows the series name as a title card, and the format is logged
with each draft so the weekly review can compare formats.
"""
from datetime import datetime, timedelta, timezone

from . import llm, state

FORMATS = {
    "early_signal": {
        "name": "Early Signal",
        "seconds": 33,
        "hook": "This is about to be everywhere. Here's why.",
        "beats": [
            "Hook (use or adapt the hook template).",
            "The one number that proves it's early, taken from the RADAR NUMBERS below "
            "(e.g. 'Wikipedia views jumped 4x in a day'). Never invent a number; if none is given, "
            "say it's 'just starting to spike' instead.",
            "What it is, in one line.",
            "Why it's catching on right now.",
            "End on a line in the spirit of: follow so you hear about the next one first.",
        ],
    },
    "why_everyone": {
        "name": "Why Is Everyone Talking About…?",
        "seconds": 38,
        "hook": "Why is everyone suddenly talking about X?",
        "beats": [
            "Hook (use or adapt the hook template).",
            "What it is.",
            "The trigger event: why now.",
            "The two details people are sharing most.",
            "Close with a question that invites comments.",
        ],
    },
    "catch_up": {
        "name": "The 40-Second Catch-Up",
        "seconds": 40,
        "hook": "Seeing X this week? Here's what you need to know.",
        "beats": [
            "Hook (use or adapt the hook template).",
            "What it is and when it's out (only if the date is in the sources).",
            "The 2-3 things worth knowing beforehand.",
            "Say plainly: no spoilers here.",
            "End on a line in the spirit of: are you seeing it?",
            "B-roll must be generic (cinema, audience, popcorn, screens) — never trailers, posters or actors.",
        ],
    },
    "wait_real": {
        "name": "Wait, That's Real?",
        "seconds": 36,
        "hook": "X is real, and the internet just found out.",
        "beats": [
            "Hook (use or adapt the hook template).",
            "Surprising fact one — start the scene with 'One:'.",
            "Surprising fact two — start with 'Two:'.",
            "Surprising fact three — start with 'Three:'.",
            "Why it's trending now.",
            "End on a line in the spirit of: which one surprised you?",
        ],
    },
    "todays_index": {
        "name": "Today's Index",
        "seconds": 45,
        "hook": "3 things the internet started caring about today.",
        "beats": [
            "Hook (use or adapt the hook template).",
            "Topic 1 in about 12 seconds: what it is and why people care. Start with 'Number one:'.",
            "Topic 2 the same way ('Number two:').",
            "Topic 3 the same way ('Number three:').",
            "End on a line in the spirit of: which one will last?",
        ],
    },
    "weeks_index": {
        "name": "The Week's Index",
        "seconds": 50,  # longer would risk Telegram's 20 MB limit at the current bitrate
        "hook": "The 5 things the internet cared about this week.",
        "beats": [
            "Hook (use or adapt the hook template).",
            "Topics 5 down to 1, about 8 seconds each, counted down ('Number five:' … 'Number one:'). "
            "Use the order given (it is already ranked; the last listed is number one).",
            "End on a line in the spirit of: what did we miss?",
        ],
    },
}

ROUNDUP_SIZE = {"todays_index": 3, "weeks_index": 5}


def choose_format(trend: dict) -> str:
    """Rules 1-4 from the approved playbook, first match wins."""
    if trend.get("stage") == "early":
        return "early_signal"
    kind = trend.get("kind", "other")
    if kind == "release":
        return "catch_up"
    has_wiki = "wikipedia" in trend.get("sources", [])
    if kind == "oddity" and has_wiki and trend.get("stage") != "late":
        return "wait_real"
    return "why_everyone"


def roundup_format(today_is_sunday: bool) -> str:
    return "weeks_index" if today_is_sunday else "todays_index"


def is_sunday() -> bool:
    return datetime.now(timezone.utc).weekday() == 6


# ── Week radar: best score per topic over the last 7 days (feeds The Week's Index) ──

def remember_radar(ranked: list[dict]) -> dict:
    week = state.load("radar_week", {})
    now = datetime.now(timezone.utc)
    for t in ranked:
        key = t["topic"].lower().strip()
        old = week.get(key)
        if not old or t["score"] > old["score"]:
            week[key] = {
                "topic": t["topic"], "angle": t.get("angle", ""), "score": t["score"],
                "stage": t["stage"], "sources": t["sources"], "kind": t.get("kind", "other"),
                "signals": [{k: s.get(k) for k in ("source", "title", "url", "context")}
                            for s in t.get("signals", [])[:3]],
                "seen": now.isoformat(timespec="seconds"),
            }
        else:
            old["seen"] = now.isoformat(timespec="seconds")
    cutoff = (now - timedelta(days=7)).isoformat()
    week = {k: v for k, v in week.items() if v["seen"] >= cutoff}
    state.save("radar_week", week)
    return week


def week_top(week: dict, n: int) -> list[dict]:
    return sorted(week.values(), key=lambda t: t["score"], reverse=True)[:n]


# ── 7-day duplicate check (approved by the owner 2026-12-18) ──

DUPLICATE_PROMPT = """You check a short-form video channel's draft queue for repeats.

Reels drafted in the last 7 days (topic — angle):
{recent}

Candidate topics from today's trend radar (id | topic — angle | why it's trending):
{candidates}

A candidate is a DUPLICATE if it covers the same subject as a recent reel (same film, person, event,
law, concept — even under a different name or angle). It is NOT a duplicate only when there is a clear
new development since then (e.g. reviews are out, a release date was announced, a ruling happened),
and you must say in one sentence what is new.

Return JSON only: [{{"id": 0, "duplicate": true/false, "of": "recent topic or empty", "whats_new": "one sentence or empty"}}]"""


def drop_duplicates(ranked: list[dict], drafts: dict, cfg: dict) -> tuple[list[dict], list[str]]:
    """Returns (kept, notes). Fails open: if the check itself errors, nothing is dropped."""
    cutoff = (datetime.now(timezone.utc) - timedelta(days=7)).isoformat()
    recent = [d for d in drafts.values() if d.get("created", "") >= cutoff]
    if not recent or not ranked:
        return ranked, []
    rec_lines = []
    for d in recent:
        topics = d.get("topics") or [d["trend"]["topic"]]
        rec_lines.append(f"- {' / '.join(topics)} — {d['trend'].get('angle', '')[:140]}")
    cand_lines = "\n".join(f"{i} | {t['topic']} — {t.get('angle', '')[:140]} | {t.get('why', '')[:120]}"
                           for i, t in enumerate(ranked))
    try:
        verdicts = llm.ask_json(DUPLICATE_PROMPT.format(recent="\n".join(rec_lines),
                                                        candidates=cand_lines), cfg)
    except Exception as e:  # never block drafting because the checker failed
        return ranked, [f"duplicate check skipped: {str(e)[:150]}"]
    dup = {}
    for v in verdicts if isinstance(verdicts, list) else []:
        if isinstance(v.get("id"), int) and 0 <= v["id"] < len(ranked):
            dup[v["id"]] = v
    kept, notes = [], []
    for i, t in enumerate(ranked):
        v = dup.get(i, {})
        if v.get("duplicate"):
            notes.append(f"skipped \"{t['topic']}\" as a repeat of \"{v.get('of', '')}\"")
            continue
        if v.get("whats_new") and v.get("of"):
            t["whats_new"] = v["whats_new"]
        kept.append(t)
    return kept, notes
