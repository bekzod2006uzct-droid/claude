#!/usr/bin/env python3
"""Telegram MCP server — read-only personal account access via Telethon."""

import asyncio
from typing import Optional
from mcp.server.fastmcp import FastMCP
import tools as tg

mcp = FastMCP("telegram")


@mcp.tool()
async def get_dialogs(limit: int = 20) -> list[dict]:
    """Return the last N dialogs (chats / DMs / channels).

    Args:
        limit: Number of dialogs to return (default 20, max 100).
    """
    limit = max(1, min(limit, 100))
    return await tg.get_dialogs(limit)


@mcp.tool()
async def get_messages(
    dialog_id: int,
    limit: int = 30,
    offset_date: Optional[str] = None,
) -> list[dict]:
    """Return messages from a specific dialog.

    Args:
        dialog_id: Telegram dialog/chat ID (from get_dialogs).
        limit: Number of messages to return (default 30, max 100).
        offset_date: ISO-8601 datetime — return messages before this date.
    """
    limit = max(1, min(limit, 100))
    return await tg.get_messages(dialog_id, limit, offset_date)


@mcp.tool()
async def search_messages(
    query: str,
    dialog_id: Optional[int] = None,
    limit: int = 20,
) -> list[dict]:
    """Full-text search across all dialogs or one specific dialog.

    Args:
        query: Search string.
        dialog_id: If provided, restrict search to this dialog.
        limit: Max results to return (default 20).
    """
    limit = max(1, min(limit, 100))
    return await tg.search_messages(query, dialog_id, limit)


@mcp.tool()
async def get_unread_messages(limit: int = 50) -> list[dict]:
    """Return unread messages across all dialogs.

    Args:
        limit: Max number of messages to return (default 50).
    """
    limit = max(1, min(limit, 200))
    return await tg.get_unread_messages(limit)


@mcp.tool()
async def get_stats(days: int = 7) -> dict:
    """Return messaging statistics for the past N days.

    Args:
        days: Number of days to look back (default 7).
    """
    days = max(1, min(days, 90))
    return await tg.get_stats(days)


@mcp.tool()
async def get_dialog_info(dialog_id: int) -> dict:
    """Return detailed info about a specific dialog.

    Args:
        dialog_id: Telegram dialog/chat ID (from get_dialogs).
    """
    return await tg.get_dialog_info(dialog_id)


if __name__ == "__main__":
    mcp.run(transport="stdio")
