"""Feedback loop: checks how posted reels performed and tells the writer
which hooks/topics worked, so each new script learns from the last ones."""
import requests

from .config import secret


def refresh_stats(drafts: dict) -> None:
    key = secret("YOUTUBE_API_KEY")
    ids = {}
    for did, d in drafts.items():
        link = (d.get("published", {}).get("youtube") or {}).get("result", "")
        if "shorts/" in link:
            ids[link.rsplit("/", 1)[-1]] = did
    if not key or not ids:
        return
    vid_list = list(ids)
    for i in range(0, len(vid_list), 50):
        r = requests.get("https://www.googleapis.com/youtube/v3/videos", params={
            "part": "statistics", "id": ",".join(vid_list[i:i + 50]), "key": key}, timeout=30)
        if not r.ok:
            return
        for item in r.json().get("items", []):
            s = item["statistics"]
            drafts[ids[item["id"]]]["stats"] = {
                "views": int(s.get("viewCount", 0)), "likes": int(s.get("likeCount", 0)),
                "comments": int(s.get("commentCount", 0))}


def learnings(drafts: dict) -> str:
    # "outdated" drafts are left out on purpose: they were cleared for age, not disliked.
    out = ""
    rejected = [d["trend"]["topic"] for d in drafts.values() if d.get("status") == "rejected"][-5:]
    if rejected:
        out += "Topics the owner rejected (avoid similar): " + "; ".join(rejected) + "\n"
    posted = [d for d in drafts.values() if d.get("stats")]
    if len(posted) >= 3:
        posted.sort(key=lambda d: d["stats"]["views"], reverse=True)

        def fmt(d):
            return (f"- {d['stats']['views']} views | format={d.get('format', 'why_everyone')} | "
                    f"stage={d['trend']['stage']} | "
                    f"topic: {d['trend']['topic']} | hook: \"{d['script']['scenes'][0]['text']}\"")
        out += "Best performers:\n" + "\n".join(map(fmt, posted[:3]))
        out += "\nWorst performers:\n" + "\n".join(map(fmt, posted[-3:]))
        out += "\nCopy what the best hooks do; avoid what the worst ones do."
    out += format_summary(drafts)
    return out


def format_summary(drafts: dict) -> str:
    """Approval rate and average views per series, once a series has 3+ decided drafts."""
    by = {}
    for d in drafts.values():
        f = d.get("format")
        if not f:
            continue
        b = by.setdefault(f, {"approved": 0, "rejected": 0, "views": []})
        if d.get("status") in ("approved", "posted", "published"):
            b["approved"] += 1
        elif d.get("status") == "rejected":
            b["rejected"] += 1
        if d.get("stats"):
            b["views"].append(d["stats"]["views"])
    lines = []
    for f, b in sorted(by.items()):
        decided = b["approved"] + b["rejected"]
        if decided < 3:
            continue
        line = f"- {f}: {b['approved']}/{decided} approved"
        if b["views"]:
            line += f", avg {sum(b['views']) // len(b['views'])} views over {len(b['views'])} posts"
        lines.append(line)
    return ("\nBy series:\n" + "\n".join(lines)) if lines else ""
