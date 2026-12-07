"""Tiny JSON state store kept in state/ and committed back by the workflow."""
import json
from datetime import datetime, timezone

from .config import STATE_DIR


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def today() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def load(name: str, default):
    path = STATE_DIR / f"{name}.json"
    if path.exists():
        with open(path) as f:
            return json.load(f)
    return default


def save(name: str, data) -> None:
    STATE_DIR.mkdir(exist_ok=True)
    with open(STATE_DIR / f"{name}.json", "w") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
