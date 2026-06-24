import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

def _prompt(env_key: str, label: str, secret: bool = False) -> str:
    value = os.environ.get(env_key, "").strip()
    if value:
        return value
    import getpass
    fn = getpass.getpass if secret else input
    return fn(f"{label}: ").strip()

def get_credentials():
    api_id_str = _prompt("TELEGRAM_API_ID", "Telegram API ID")
    api_hash = _prompt("TELEGRAM_API_HASH", "Telegram API Hash", secret=True)
    return int(api_id_str), api_hash

SESSION_NAME = os.getenv("TELEGRAM_SESSION_NAME", "telegram_mcp_session")
SESSION_DIR = Path(os.getenv("TELEGRAM_SESSION_DIR", str(Path.home() / ".telegram-mcp")))
SESSION_DIR.mkdir(parents=True, exist_ok=True)
SESSION_PATH = SESSION_DIR / SESSION_NAME
