"""Real pictures of the actual subject, from Wikimedia Commons (owner-approved 2026-12-18).

Only free-licence files (public domain, CC0, CC BY, CC BY-SA) that live on Commons are used, so
non-free film posters and logos uploaded to English Wikipedia are never picked. Pages about people
or fictional characters are skipped: no real-person likenesses, no copyrighted characters.
Every image used is credited in the post caption.
"""
import re
from pathlib import Path
from urllib.parse import quote, unquote

import requests

UA = {"User-Agent": "reels-agent/1.0 (The Attention Index; github.com/Rockinthemkicks/reels-agent)"}
FREE = re.compile(r"^(public domain|pd\b|cc0|cc[ -]by(?:[ -]sa)?[ -]\d)", re.I)
BLOCKED_KINDS = {
    "Q5",         # human
    "Q95074",     # fictional character
    "Q15632617",  # fictional human
    "Q4167410",   # disambiguation page
}
BLOCKED_NAME = re.compile(r"logo|poster|cover|screenshot|wordmark|icon", re.I)


def _wikidata_kinds(qid: str) -> set[str]:
    r = requests.get("https://www.wikidata.org/w/api.php", headers=UA, timeout=20, params={
        "action": "wbgetclaims", "entity": qid, "property": "P31", "format": "json"})
    r.raise_for_status()
    claims = r.json().get("claims", {}).get("P31", [])
    return {c["mainsnak"].get("datavalue", {}).get("value", {}).get("id", "") for c in claims}


def _commons_info(filename: str) -> dict | None:
    r = requests.get("https://commons.wikimedia.org/w/api.php", headers=UA, timeout=20, params={
        "action": "query", "titles": f"File:{filename}", "prop": "imageinfo",
        "iiprop": "url|extmetadata|mime", "iiurlwidth": 1400, "format": "json"})
    r.raise_for_status()
    page = next(iter(r.json().get("query", {}).get("pages", {}).values()), {})
    if "imageinfo" not in page:  # not on Commons (e.g. a non-free local upload)
        return None
    return page["imageinfo"][0]


def _plain(html: str) -> str:
    return re.sub(r"<[^>]+>", "", html or "").strip()


def find_image(article: str) -> dict | None:
    """Returns {"url", "credit"} for the article's lead image if it is safe and free, else None."""
    if not article:
        return None
    try:
        s = requests.get("https://en.wikipedia.org/api/rest_v1/page/summary/" + quote(article.replace(" ", "_")),
                         headers=UA, timeout=20)
        if not s.ok:
            return None
        s = s.json()
        if s.get("type") != "standard" or not s.get("originalimage"):
            return None
        qid = s.get("wikibase_item")
        if not qid or _wikidata_kinds(qid) & BLOCKED_KINDS:
            return None
        filename = unquote(s["originalimage"]["source"].rsplit("/", 1)[-1])
        if BLOCKED_NAME.search(filename) or filename.lower().endswith((".svg", ".gif")):
            return None
        info = _commons_info(filename)
        if not info or not info.get("mime", "").startswith("image/"):
            return None
        meta = info.get("extmetadata", {})
        lic = _plain(meta.get("LicenseShortName", {}).get("value", ""))
        if not FREE.search(lic) or _plain(meta.get("Restrictions", {}).get("value", "")):
            return None
        author = _plain(meta.get("Artist", {}).get("value", "")) or "unknown author"
        return {"url": info.get("thumburl") or info["url"],
                "credit": f"{filename.rsplit('.', 1)[0]} by {author[:80]}, {lic}, via Wikimedia Commons"}
    except Exception as e:  # pictures are a bonus: never fail a reel over one
        print(f"[images] skipped '{article}': {str(e)[:120]}")
        return None


def download(url: str, dest: Path) -> Path:
    r = requests.get(url, headers=UA, timeout=60)
    r.raise_for_status()
    dest.write_bytes(r.content)
    return dest
