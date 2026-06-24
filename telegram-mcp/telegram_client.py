import asyncio
import sys
from telethon import TelegramClient
from telethon.errors import SessionPasswordNeededError
from config import API_ID, API_HASH, SESSION_PATH

_client: TelegramClient | None = None
_lock = asyncio.Lock()


async def get_client() -> TelegramClient:
    global _client
    async with _lock:
        if _client is not None and _client.is_connected():
            return _client
        client = TelegramClient(str(SESSION_PATH), API_ID, API_HASH)
        await client.connect()
        if not await client.is_user_authorized():
            raise RuntimeError(
                "Telegram session not authenticated. "
                "Run `python3 auth.py` first to log in with your phone number."
            )
        _client = client
        return _client


async def disconnect():
    global _client
    if _client is not None:
        await _client.disconnect()
        _client = None
