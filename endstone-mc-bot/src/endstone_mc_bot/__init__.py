"""
EndStone Minecraft Telegram Bot Plugin

A comprehensive Telegram bot plugin for Minecraft Bedrock servers running on EndStone.
Features:
- Server management via RCON
- Donation system with admin approval
- Admin panel with player management
- Real-time notifications and broadcasting
"""

from .plugin import MCBotPlugin

__all__ = ["MCBotPlugin"]
__version__ = "1.0.0"
