#!/usr/bin/env python3
"""Interactive first-run authentication helper.

Usage:
  python3 auth.py --phone +998XXXXXXXXX          # step 1: send code
  python3 auth.py --phone +998XXXXXXXXX --code 12345  # step 2: sign in
"""
import asyncio
import argparse
import json
from pathlib import Path
from telethon import TelegramClient
from telethon.errors import SessionPasswordNeededError
from config import get_credentials, SESSION_PATH

PENDING_FILE = Path(str(SESSION_PATH) + ".pending_phone")


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--phone", help="Phone number in international format")
    parser.add_argument("--code", help="SMS/app code from Telegram")
    parser.add_argument("--password", help="2FA password (if enabled)")
    args = parser.parse_args()

    api_id, api_hash = get_credentials()
    client = TelegramClient(str(SESSION_PATH), api_id, api_hash)
    await client.connect()

    if await client.is_user_authorized():
        me = await client.get_me()
        print(f"Already authenticated as: {me.first_name} (@{me.username})")
        await client.disconnect()
        return

    # Step 1: send code
    if args.phone and not args.code:
        await client.send_code_request(args.phone)
        PENDING_FILE.write_text(args.phone)
        print(f"CODE_SENT: Code sent to {args.phone}. Now run with --code <code>")
        await client.disconnect()
        return

    # Step 2: sign in with code
    if args.code:
        phone = args.phone or (PENDING_FILE.read_text().strip() if PENDING_FILE.exists() else None)
        if not phone:
            print("ERROR: --phone required")
            return
        try:
            await client.sign_in(phone, args.code)
        except SessionPasswordNeededError:
            if args.password:
                await client.sign_in(password=args.password)
            else:
                print("2FA_REQUIRED: Run again with --password <your_password>")
                await client.disconnect()
                return
        if PENDING_FILE.exists():
            PENDING_FILE.unlink()
        me = await client.get_me()
        print(f"SUCCESS: Authenticated as {me.first_name} (@{me.username})")
        print(f"Session saved to: {SESSION_PATH}.session")
        await client.disconnect()
        return

    # Interactive fallback
    phone = input("Phone number (+XXXXXXXXXXX): ").strip()
    await client.send_code_request(phone)
    code = input("SMS code: ").strip()
    try:
        await client.sign_in(phone, code)
    except SessionPasswordNeededError:
        password = input("2FA password: ").strip()
        await client.sign_in(password=password)
    me = await client.get_me()
    print(f"SUCCESS: Authenticated as {me.first_name} (@{me.username})")
    await client.disconnect()


if __name__ == "__main__":
    asyncio.run(main())
