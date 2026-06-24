# Telegram MCP Server

Read-only MCP server that gives Claude access to your personal Telegram account via [Telethon](https://docs.telethon.dev/) (MTProto).

---

## 1 — Get your API credentials

1. Go to **https://my.telegram.org** and log in with your phone number.
2. Click **"API development tools"**.
3. Fill in the form (App title and Short name can be anything, e.g. `MCP` / `mcp`).
4. Copy your **App api_id** (a number) and **App api_hash** (a hex string).

---

## 2 — Install dependencies

Requires **Python 3.11+**.

```bash
cd telegram-mcp
pip install -r requirements.txt
```

> **Note:** `pyaes` may fail to build a wheel on some systems. If it does, install it manually:
> ```bash
> pip download pyaes --no-deps -d /tmp/pyaes_pkg
> tar xzf /tmp/pyaes_pkg/pyaes-*.tar.gz -C /tmp
> cp -r /tmp/pyaes-*/pyaes "$(python3 -c 'import site; print(site.getsitepackages()[0])')"
> ```
> Then re-run `pip install -r requirements.txt --no-deps` for telethon, or just
> `pip install -r requirements.txt` (pyaes is already present, the build error is harmless).

---

## 3 — Configure credentials

```bash
cp .env.example .env
```

Edit `.env` and fill in your values:

```
TELEGRAM_API_ID=12345678
TELEGRAM_API_HASH=abcdef1234567890abcdef1234567890
TELEGRAM_SESSION_NAME=brendready_session
```

---

## 4 — First-run authentication

Run the auth helper **once** from a terminal (it needs interactive input for the SMS code):

```bash
python3 auth.py
```

You will be prompted for:
1. Your phone number in international format (e.g. `+1234567890`)
2. The confirmation code Telegram sends you (via SMS or the Telegram app)
3. Your two-step verification password *(only if you have one enabled)*

The session is saved to `~/.telegram-mcp/<session_name>.session`. Subsequent runs of the MCP server will reuse it — no re-authentication needed.

---

## 5 — Add to Claude Code

Find the absolute path to `main.py`:

```bash
realpath main.py
# e.g. /home/alice/telegram-mcp/main.py
```

Add the following snippet to `~/.claude/claude_code_config.json` (create the file if it doesn't exist):

```json
{
  "mcpServers": {
    "telegram": {
      "command": "python3",
      "args": ["/absolute/path/to/telegram-mcp/main.py"],
      "env": {
        "TELEGRAM_API_ID": "YOUR_API_ID",
        "TELEGRAM_API_HASH": "YOUR_API_HASH",
        "TELEGRAM_SESSION_NAME": "brendready_session"
      }
    }
  }
}
```

Replace `/absolute/path/to/telegram-mcp/main.py`, `YOUR_API_ID`, and `YOUR_API_HASH` with your actual values.

Restart Claude Code after saving the config.

---

## 6 — Available MCP tools

| Tool | Description | Key params |
|---|---|---|
| `get_dialogs` | List recent chats/DMs/channels | `limit` (default 20) |
| `get_messages` | Messages from a specific dialog | `dialog_id`, `limit`, `offset_date` |
| `search_messages` | Full-text search | `query`, `dialog_id` (optional), `limit` |
| `get_unread_messages` | All unread messages | `limit` (default 50) |
| `get_stats` | Activity stats for past N days | `days` (default 7) |
| `get_dialog_info` | Info about a specific dialog | `dialog_id` |

---

## 7 — Example Claude prompts

```
Show me my 10 most recent Telegram conversations.

What unread messages do I have on Telegram?

Search my Telegram for messages about "project deadline".

Who was I chatting with most this week on Telegram?

Show me the last 20 messages from dialog ID -1001234567890.

What's my Telegram activity summary for the past 14 days?
```

---

## Security notes

- **Read-only**: The server exposes no write tools. Claude cannot send messages, delete anything, or modify your account.
- **Session file**: `~/.telegram-mcp/*.session` contains your Telegram auth token. Keep it private and never commit it.
- **`.env`**: Never commit your `.env` file. It is listed in `.gitignore` by default.
