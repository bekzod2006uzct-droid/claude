#!/usr/bin/env python3
"""Interactive first-run authentication helper.
Run this once: python3 auth.py
It will prompt for your phone number and the SMS/app code from Telegram.
"""
import asyncio
from telethon import TelegramClient
from telethon.errors import SessionPasswordNeededError
from config import get_credentials, SESSION_PATH


async def main():
    api_id, api_hash = get_credentials()
    client = TelegramClient(str(SESSION_PATH), api_id, api_hash)
    await client.connect()

    if await client.is_user_authorized():
        me = await client.get_me()
        print(f"Already authenticated as: {me.first_name} (@{me.username})")
        await client.disconnect()
        return

    phone = input("Enter your phone number (international format, e.g. +1234567890): ").strip()
    await client.send_code_request(phone)
    code = input("Enter the code you received from Telegram: ").strip()

    try:
        await client.sign_in(phone, code)
    except SessionPasswordNeededError:
        password = input("Two-step verification enabled. Enter your password: ").strip()
        await client.sign_in(password=password)

    me = await client.get_me()
    print(f"\nAuthenticated successfully as: {me.first_name} (@{me.username})")
    print(f"Session saved to: {SESSION_PATH}.session")
    await client.disconnect()


if __name__ == "__main__":
    asyncio.run(main())
