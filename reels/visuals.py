"""Royalty-free vertical B-roll from Pexels (free API, commercial use allowed)."""
from pathlib import Path

import requests

from .config import secret


def find_clip(query: str, used: set, min_seconds: float) -> str | None:
    key = secret("PEXELS_API_KEY", required=True)
    for q in (query, " ".join(query.split()[:2]), "abstract background"):
        r = requests.get("https://api.pexels.com/videos/search",
                         headers={"Authorization": key},
                         params={"query": q, "orientation": "portrait", "per_page": 15},
                         timeout=30)
        r.raise_for_status()
        for v in r.json().get("videos", []):
            if v["id"] in used or v.get("duration", 0) < min(min_seconds, 4):
                continue
            files = [f for f in v["video_files"]
                     if f.get("height") and f.get("width") and f["height"] > f["width"]
                     and f["file_type"] == "video/mp4"]
            if not files:
                continue
            best = min(files, key=lambda f: abs(f["height"] - 1920))
            used.add(v["id"])
            return best["link"]
    return None


def download(url: str, dest: Path) -> Path:
    with requests.get(url, stream=True, timeout=120) as r:
        r.raise_for_status()
        with open(dest, "wb") as f:
            for chunk in r.iter_content(1 << 20):
                f.write(chunk)
    return dest
