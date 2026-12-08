"""Minimal Claude API client that returns parsed JSON."""
import json
import re
import time

import requests

from .config import secret

try:  # the team handbook + newest lessons go in front of every prompt
    from handbook import kit as _handbook
except Exception:  # pragma: no cover
    _handbook = None


def ask_json(prompt: str, cfg: dict, system: str = "") -> dict | list:
    key = secret("ANTHROPIC_API_KEY", required=True)
    body = {
        "model": cfg["llm"]["model"],
        "max_tokens": cfg["llm"]["max_tokens"],
        "messages": [{"role": "user", "content": prompt}],
    }
    if _handbook:
        system = _handbook.with_context(system)
    if system:
        body["system"] = system
    for attempt in range(3):
        r = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers={"x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"},
            json=body,
            timeout=180,
        )
        if r.status_code in (429, 500, 529) and attempt < 2:
            time.sleep(10 * (attempt + 1))
            continue
        r.raise_for_status()
        break
    text = "".join(b.get("text", "") for b in r.json()["content"])
    return _extract_json(text)


def _extract_json(text: str):
    fenced = re.search(r"```(?:json)?\s*(.*?)```", text, re.S)
    if fenced:
        text = fenced.group(1)
    start = min([i for i in (text.find("{"), text.find("[")) if i != -1], default=-1)
    if start == -1:
        raise ValueError(f"No JSON in model reply: {text[:300]}")
    return json.loads(text[start:text.rfind("}" if text[start] == "{" else "]") + 1])
