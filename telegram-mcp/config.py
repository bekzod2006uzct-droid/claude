import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

API_ID = int(os.environ["TELEGRAM_API_ID"])
API_HASH = os.environ["TELEGRAM_API_HASH"]
SESSION_NAME = os.getenv("TELEGRAM_SESSION_NAME", "telegram_mcp_session")
SESSION_DIR = Path(os.getenv("TELEGRAM_SESSION_DIR", str(Path.home() / ".telegram-mcp")))
SESSION_DIR.mkdir(parents=True, exist_ok=True)
SESSION_PATH = SESSION_DIR / SESSION_NAME
