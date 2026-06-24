import asyncio
from datetime import datetime, timezone, timedelta
from typing import Optional
from telethon.tl.types import (
    User, Chat, Channel,
    MessageMediaPhoto, MessageMediaDocument, MessageMediaWebPage,
    MessageMediaContact, MessageMediaGeo, MessageMediaPoll,
)
from telegram_client import get_client

RATE_DELAY = 0.5  # seconds between Telegram API calls


def _dialog_type(entity) -> str:
    if isinstance(entity, User):
        return "bot" if entity.bot else "user"
    if isinstance(entity, Chat):
        return "group"
    if isinstance(entity, Channel):
        return "channel" if entity.broadcast else "supergroup"
    return "unknown"


def _media_type(msg) -> Optional[str]:
    if msg.media is None:
        return None
    if isinstance(msg.media, MessageMediaPhoto):
        return "photo"
    if isinstance(msg.media, MessageMediaDocument):
        return "document"
    if isinstance(msg.media, MessageMediaWebPage):
        return "webpage"
    if isinstance(msg.media, MessageMediaContact):
        return "contact"
    if isinstance(msg.media, MessageMediaGeo):
        return "location"
    if isinstance(msg.media, MessageMediaPoll):
        return "poll"
    return "media"


def _sender_name(msg) -> str:
    if msg.sender is None:
        return "Unknown"
    if isinstance(msg.sender, User):
        parts = [msg.sender.first_name or "", msg.sender.last_name or ""]
        return " ".join(p for p in parts if p) or msg.sender.username or "Unknown"
    if hasattr(msg.sender, "title"):
        return msg.sender.title
    return "Unknown"


def _fmt_date(dt: Optional[datetime]) -> Optional[str]:
    if dt is None:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.isoformat()


async def get_dialogs(limit: int = 20) -> list[dict]:
    client = await get_client()
    results = []
    async for dialog in client.iter_dialogs(limit=limit):
        last_msg = dialog.message
        results.append({
            "id": dialog.id,
            "name": dialog.name,
            "type": _dialog_type(dialog.entity),
            "unread_count": dialog.unread_count,
            "last_message_preview": (last_msg.text[:120] if last_msg and last_msg.text else None),
            "last_date": _fmt_date(dialog.date),
        })
        await asyncio.sleep(0)  # yield
    return results


async def get_messages(
    dialog_id: int,
    limit: int = 30,
    offset_date: Optional[str] = None,
) -> list[dict]:
    client = await get_client()
    kwargs: dict = {"limit": limit}
    if offset_date:
        kwargs["offset_date"] = datetime.fromisoformat(offset_date)

    results = []
    entity = await client.get_entity(dialog_id)
    await asyncio.sleep(RATE_DELAY)
    async for msg in client.iter_messages(entity, **kwargs):
        results.append({
            "id": msg.id,
            "sender_name": _sender_name(msg),
            "text": msg.text or "",
            "date": _fmt_date(msg.date),
            "media_type": _media_type(msg),
        })
        await asyncio.sleep(0)
    return results


async def search_messages(
    query: str,
    dialog_id: Optional[int] = None,
    limit: int = 20,
) -> list[dict]:
    client = await get_client()
    results = []

    if dialog_id is not None:
        entity = await client.get_entity(dialog_id)
        await asyncio.sleep(RATE_DELAY)
        dialog_name = getattr(entity, "title", None) or getattr(entity, "first_name", "Unknown")
        async for msg in client.iter_messages(entity, search=query, limit=limit):
            results.append({
                "dialog_name": dialog_name,
                "dialog_id": dialog_id,
                "sender": _sender_name(msg),
                "text": msg.text or "",
                "date": _fmt_date(msg.date),
            })
            await asyncio.sleep(0)
    else:
        async for dialog in client.iter_dialogs(limit=200):
            await asyncio.sleep(RATE_DELAY)
            async for msg in client.iter_messages(dialog.entity, search=query, limit=5):
                results.append({
                    "dialog_name": dialog.name,
                    "dialog_id": dialog.id,
                    "sender": _sender_name(msg),
                    "text": msg.text or "",
                    "date": _fmt_date(msg.date),
                })
                await asyncio.sleep(0)
            if len(results) >= limit:
                break
    return results[:limit]


async def get_unread_messages(limit: int = 50) -> list[dict]:
    client = await get_client()
    results = []
    async for dialog in client.iter_dialogs():
        if dialog.unread_count == 0:
            continue
        await asyncio.sleep(RATE_DELAY)
        fetch = min(dialog.unread_count, limit - len(results))
        async for msg in client.iter_messages(dialog.entity, limit=fetch):
            results.append({
                "dialog_name": dialog.name,
                "dialog_id": dialog.id,
                "sender": _sender_name(msg),
                "text": msg.text or "",
                "date": _fmt_date(msg.date),
            })
            await asyncio.sleep(0)
        if len(results) >= limit:
            break
    return results


async def get_stats(days: int = 7) -> dict:
    client = await get_client()
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    me = await client.get_me()
    my_id = me.id

    total_received = 0
    total_sent = 0
    messages_per_day: dict[str, int] = {}
    dialog_counts: dict[str, int] = {}

    async for dialog in client.iter_dialogs(limit=50):
        await asyncio.sleep(RATE_DELAY)
        dialog_msg_count = 0
        async for msg in client.iter_messages(dialog.entity, offset_date=cutoff, reverse=True):
            if msg.date and msg.date < cutoff:
                continue
            day_key = msg.date.strftime("%Y-%m-%d") if msg.date else "unknown"
            messages_per_day[day_key] = messages_per_day.get(day_key, 0) + 1
            dialog_msg_count += 1
            sender_id = msg.sender_id
            if sender_id == my_id:
                total_sent += 1
            else:
                total_received += 1
            await asyncio.sleep(0)
        if dialog_msg_count > 0:
            dialog_counts[dialog.name] = dialog_msg_count

    most_active = sorted(dialog_counts.items(), key=lambda x: x[1], reverse=True)[:10]
    return {
        "total_messages_received": total_received,
        "total_messages_sent": total_sent,
        "most_active_dialogs": [{"name": n, "count": c} for n, c in most_active],
        "messages_per_day": dict(sorted(messages_per_day.items())),
    }


async def get_dialog_info(dialog_id: int) -> dict:
    client = await get_client()
    entity = await client.get_entity(dialog_id)
    await asyncio.sleep(RATE_DELAY)

    info: dict = {
        "id": dialog_id,
        "name": None,
        "type": _dialog_type(entity),
        "member_count": None,
        "description": None,
        "username": None,
    }

    if isinstance(entity, User):
        parts = [entity.first_name or "", entity.last_name or ""]
        info["name"] = " ".join(p for p in parts if p) or entity.username or str(dialog_id)
        info["username"] = entity.username
    elif isinstance(entity, (Chat, Channel)):
        info["name"] = getattr(entity, "title", None)
        info["username"] = getattr(entity, "username", None)
        if isinstance(entity, Channel):
            full = await client(
                __import__("telethon.tl.functions.channels", fromlist=["GetFullChannelRequest"])
                .GetFullChannelRequest(entity)
            )
            info["description"] = full.full_chat.about
            info["member_count"] = full.full_chat.participants_count
        elif isinstance(entity, Chat):
            info["member_count"] = entity.participants_count

    return info
