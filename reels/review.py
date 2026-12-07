"""Telegram review loop: sends drafts with ✅/❌ buttons and reads your taps.

Use a NEW bot from @BotFather (not your trading bot) — two programs polling
the same bot steal each other's messages.
"""
import json
from pathlib import Path

import requests

from .config import secret


def _api(method: str, **kw):
    token = secret("TELEGRAM_BOT_TOKEN", required=True)
    r = requests.post(f"https://api.telegram.org/bot{token}/{method}", timeout=120, **kw)
    data = r.json()
    if not data.get("ok"):
        raise RuntimeError(f"Telegram {method} failed: {data}")
    return data["result"]


def chat_id() -> str:
    return secret("TELEGRAM_CHAT_ID", required=True)


def send_text(text: str) -> None:
    for i in range(0, len(text), 4000):
        _api("sendMessage", data={"chat_id": chat_id(), "text": text[i:i + 4000],
                                  "disable_web_page_preview": "true"})


def send_draft(draft_id: str, video: Path, summary: str) -> dict:
    buttons = {"inline_keyboard": [[
        {"text": "✅ Post everywhere", "callback_data": f"approve:{draft_id}"},
        {"text": "❌ Skip", "callback_data": f"reject:{draft_id}"},
    ]]}
    with open(video, "rb") as f:
        msg = _api("sendVideo", data={
            "chat_id": chat_id(), "caption": summary[:1024], "supports_streaming": "true",
            "reply_markup": json.dumps(buttons)}, files={"video": f})
    return {"message_id": msg["message_id"], "file_id": msg["video"]["file_id"]}


def get_decisions(offset: int) -> tuple[list[dict], int]:
    """Returns ([{"action", "draft_id", "callback_id"}], new_offset)."""
    updates = _api("getUpdates", data={"offset": offset, "timeout": 0,
                                       "allowed_updates": json.dumps(["callback_query"])})
    out = []
    for u in updates:
        offset = max(offset, u["update_id"] + 1)
        cq = u.get("callback_query")
        if not cq or str(cq["message"]["chat"]["id"]) != str(chat_id()):
            continue  # ignore anyone who isn't you
        action, _, draft_id = cq.get("data", "").partition(":")
        out.append({"action": action, "draft_id": draft_id, "callback_id": cq["id"]})
    return out, offset


def ack(callback_id: str, text: str) -> None:
    try:
        _api("answerCallbackQuery", data={"callback_query_id": callback_id, "text": text})
    except RuntimeError:
        pass  # callbacks expire after a while; harmless


def download(file_id: str, dest: Path) -> Path:
    token = secret("TELEGRAM_BOT_TOKEN", required=True)
    info = _api("getFile", data={"file_id": file_id})
    r = requests.get(f"https://api.telegram.org/file/bot{token}/{info['file_path']}", timeout=300)
    r.raise_for_status()
    dest.write_bytes(r.content)
    return dest
