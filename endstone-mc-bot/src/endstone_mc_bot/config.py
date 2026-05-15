import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Telegram Configuration
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
ADMIN_PANEL_PASSWORD = os.getenv("ADMIN_PANEL_PASSWORD", "secret123")
ADMIN_CHAT_ID = os.getenv("ADMIN_CHAT_ID", "")

# RCON Configuration
RCON_HOST = os.getenv("RCON_HOST", "localhost")
RCON_PORT = int(os.getenv("RCON_PORT", 25575))
RCON_PASSWORD = os.getenv("RCON_PASSWORD", "")

# Server Configuration
SERVER_NAME = os.getenv("SERVER_NAME", "My Minecraft Server")

# Bot logs file
BOT_LOG_FILE = "bot_logs.txt"
