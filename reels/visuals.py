"""Royalty-free B-roll. Uses Pixabay (free API key) and, if you have one,
Pexels too. Landscape clips are fine — the renderer crops them to vertical."""
from pathlib import Path

import requests

from .config import secret


def _pixabay(query: str, used: set, min_seconds: float) -> str | None:
    key = secret("PIXABAY_API_KEY")
    if not key:
        return None
    r = requests.get("https://pixabay.com/api/videos/", params={
        "key": key, "q": query[:100], "per_page": 20, "safesearch": "true"}, timeout=30)
    r.raise_for_status()
    hits = r.json().get("hits", [])
    # prefer vertical clips, then longer ones
    hits.sort(key=lambda h: (h["videos"]["medium"].get("height", 0) <= h["videos"]["medium"].get("width", 1),
                             -h.get("duration", 0)))
    for h in hits:
        pid = f"pixabay-{h['id']}"
        if pid in used or h.get("duration", 0) < min(min_seconds, 4):
            continue
        v = h["videos"]
        best = next((v[s] for s in ("large", "medium", "small") if v.get(s, {}).get("url")), None)
        if best:
            used.add(pid)
            return best["url"]
    return None


def _pexels(query: str, used: set, min_seconds: float) -> str | None:
    key = secret("PEXELS_API_KEY")
    if not key:
        return None
    r = requests.get("https://api.pexels.com/videos/search", headers={"Authorization": key},
                     params={"query": query, "orientation": "portrait", "per_page": 15}, timeout=30)
    r.raise_for_status()
    for v in r.json().get("videos", []):
        pid = f"pexels-{v['id']}"
        if pid in used or v.get("duration", 0) < min(min_seconds, 4):
            continue
        files = [f for f in v["video_files"] if f.get("height") and f.get("width")
                 and f["height"] > f["width"] and f["file_type"] == "video/mp4"]
        if files:
            used.add(pid)
            return min(files, key=lambda f: abs(f["height"] - 1920))["link"]
    return None


def find_clip(query: str, used: set, min_seconds: float) -> str | None:
    if not (secret("PIXABAY_API_KEY") or secret("PEXELS_API_KEY")):
        raise RuntimeError("Missing secret PIXABAY_API_KEY (or PEXELS_API_KEY).")
    for q in (query, " ".join(query.split()[:2]), query.split()[0], "abstract background"):
        for source in (_pexels, _pixabay):
            url = source(q, used, min_seconds)
            if url:
                return url
    return None


def download(url: str, dest: Path) -> Path:
    with requests.get(url, stream=True, timeout=120) as r:
        r.raise_for_status()
        with open(dest, "wb") as f:
            for chunk in r.iter_content(1 << 20):
                f.write(chunk)
    return dest
