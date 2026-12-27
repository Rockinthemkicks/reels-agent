"""Telegram review loop: sends drafts with ✅/🕒/❌ buttons and reads your taps.

Use a NEW bot from @BotFather (not your trading bot) — two programs polling
the same bot steal each other's messages.
"""
import json
import time
from pathlib import Path

import requests

from .config import secret


TRIES = 5          # waits 2, 4, 8, 16 s between tries
RETRY_STATUS = {429, 500, 502, 503, 504}


class TelegramError(RuntimeError):
    pass


class TelegramUnreachable(TelegramError):
    """Every try failed (network, 429 or 5xx), so the same call may work later."""


def _request(verb: str, url: str, label: str, tries: int = TRIES, **kw):
    """HTTP with exponential backoff for network drops, 429 and 5xx. Error text never includes the
    URL, because it contains the bot token. A resend can at worst show a message twice."""
    for attempt in range(1, tries + 1):
        for f in (kw.get("files") or {}).values():
            f.seek(0)  # resend an upload from the start
        wait = 2 ** attempt
        try:
            r = requests.request(verb, url, **kw)
            if r.status_code not in RETRY_STATUS:
                return r
            why = f"HTTP {r.status_code}"
            if r.status_code == 429:
                try:
                    wait = max(wait, min(int(r.json()["parameters"]["retry_after"]), 60))
                except (ValueError, KeyError, TypeError):
                    pass
        except (requests.ConnectionError, requests.Timeout) as e:
            why = e.__class__.__name__
        if attempt < tries:
            print(f"[telegram] {label}: {why}; retry {attempt}/{tries - 1} in {wait}s")
            time.sleep(wait)
    raise TelegramUnreachable(f"Telegram {label} failed after {tries} tries ({why})")


def _api(method: str, **kw):
    token = secret("TELEGRAM_BOT_TOKEN", required=True)
    r = _request("POST", f"https://api.telegram.org/bot{token}/{method}", method, timeout=120, **kw)
    try:
        data = r.json()
    except ValueError:
        raise TelegramError(f"Telegram {method} failed: HTTP {r.status_code}, not JSON") from None
    if not data.get("ok"):
        raise TelegramError(f"Telegram {method} failed: {data}")
    return data["result"]


def chat_id() -> str:
    return secret("TELEGRAM_CHAT_ID", required=True)


def send_text(text: str) -> None:
    for i in range(0, len(text), 4000):
        _api("sendMessage", data={"chat_id": chat_id(), "text": text[i:i + 4000],
                                  "disable_web_page_preview": "true"})


def notify(text: str) -> bool:
    """send_text for status messages: a Telegram outage is logged, never fatal."""
    try:
        send_text(text)
        return True
    except Exception as e:
        print(f"[telegram] message not sent: {e.__class__.__name__}")
        return False


BUTTONS = 2  # version of the button set; raise it to refresh the buttons on waiting drafts


def keyboard(draft_id: str) -> str:
    return json.dumps({"inline_keyboard": [
        [{"text": "✅ Post everywhere", "callback_data": f"approve:{draft_id}"}],
        [{"text": "🕒 Outdated", "callback_data": f"outdated:{draft_id}"},
         {"text": "❌ Not for me", "callback_data": f"reject:{draft_id}"}],
    ]})


def refresh_buttons(drafts: dict) -> int:
    """Puts the current buttons on waiting drafts that were sent with an older set. Each draft is
    done once; after a dropped connection the rest wait for the next run."""
    done = 0
    for draft_id, d in drafts.items():
        tg = d.get("telegram") or {}
        if d.get("status") != "pending" or not tg.get("message_id") or tg.get("buttons", 1) >= BUTTONS:
            continue
        try:
            _api("editMessageReplyMarkup", data={
                "chat_id": chat_id(), "message_id": tg["message_id"], "reply_markup": keyboard(draft_id)})
            done += 1
        except TelegramUnreachable as e:
            print(f"[telegram] buttons not refreshed this time: {e}")
            break
        except TelegramError as e:  # already up to date, or the message was deleted: don't try again
            print(f"[telegram] buttons left as they are on {draft_id}: {e}")
        tg["buttons"] = BUTTONS
    return done


def send_draft(draft_id: str, video: Path, summary: str) -> dict:
    with open(video, "rb") as f:
        msg = _api("sendVideo", data={
            "chat_id": chat_id(), "caption": summary[:1024], "supports_streaming": "true",
            "reply_markup": keyboard(draft_id)}, files={"video": f})
    return {"message_id": msg["message_id"], "file_id": msg["video"]["file_id"],
            "buttons": BUTTONS}


def get_decisions() -> tuple[list[dict], int | None]:
    """Returns ([{"action", "draft_id", "callback_id"}], offset to confirm, or None if nothing waits).

    Never asks from a saved offset: after a week without taps Telegram may restart its numbering at random,
    and an old, higher offset would make it throw the new taps away. It hands over whatever is unconfirmed."""
    updates = _api("getUpdates", data={"timeout": 0, "allowed_updates": json.dumps(["callback_query"])})
    out, offset = [], None
    for u in updates:
        offset = u["update_id"] + 1
        cq = u.get("callback_query")
        if not cq or str(cq["message"]["chat"]["id"]) != str(chat_id()):
            continue  # ignore anyone who isn't you
        action, _, draft_id = cq.get("data", "").partition(":")
        out.append({"action": action, "draft_id": draft_id, "callback_id": cq["id"]})
        print(f"[telegram] tap {u['update_id']}: {action} {draft_id}")
    return out, offset


def confirm(offset: int) -> None:
    """Tells Telegram these taps are handled. If it fails they come back next hour, where
    already-handled drafts are ignored."""
    try:
        _api("getUpdates", data={"offset": offset, "limit": 1, "timeout": 0,
                                 "allowed_updates": json.dumps(["callback_query"])})
    except TelegramError as e:
        print(f"[telegram] taps not confirmed this time: {e}")


def ack(callback_id: str, text: str) -> None:
    try:
        _api("answerCallbackQuery", data={"callback_query_id": callback_id, "text": text})
    except Exception as e:  # callbacks expire, networks drop: the button toast is only cosmetic
        print(f"[telegram] tap not acknowledged: {e.__class__.__name__}")


def download(file_id: str, dest: Path) -> Path:
    token = secret("TELEGRAM_BOT_TOKEN", required=True)
    info = _api("getFile", data={"file_id": file_id})
    r = _request("GET", f"https://api.telegram.org/file/bot{token}/{info['file_path']}", "file download", timeout=300)
    if not r.ok:
        raise TelegramError(f"Telegram file download failed: HTTP {r.status_code}")
    dest.write_bytes(r.content)
    return dest
