from endstone import Plugin, event_handler
from endstone.event import PlayerJoinEvent, PlayerLeaveEvent
from endstone.command import Command
from typing import Optional
import asyncio
import threading

from .bot import TelegramBot
from .config import TELEGRAM_BOT_TOKEN


class MCBotPlugin(Plugin):
    """Main EndStone plugin class for Telegram bot integration."""
    
    api_version = "0.11"
    
    def __init__(self):
        super().__init__()
        self.bot: Optional[TelegramBot] = None
        self.bot_thread: Optional[threading.Thread] = None
        self.server = None
    
    def on_enable(self):
        """Called when the plugin is enabled."""
        self.logger.info("MCBotPlugin is enabling...")
        
        # Get server instance
        self.server = self.get_server()
        
        # Register events
        self.register_events(self)
        
        # Register commands
        self.register_commands()
        
        # Initialize and start Telegram bot
        if TELEGRAM_BOT_TOKEN:
            self.bot = TelegramBot(self)
            self.start_bot_thread()
        else:
            self.logger.warning("TELEGRAM_BOT_TOKEN not set, bot will not start")
        
        self.logger.info("MCBotPlugin enabled successfully!")
    
    def on_disable(self):
        """Called when the plugin is disabled."""
        self.logger.info("MCBotPlugin is disabling...")
        
        # Stop the bot
        if self.bot:
            self.stop_bot()
        
        self.logger.info("MCBotPlugin disabled")
    
    def register_commands(self):
        """Register Minecraft commands."""
        command_map = self.server.get_command_map()
        
        # Create /tgbot command
        tgbot_command = Command(
            name="tgbot",
            description="Telegram Bot Management - control the Telegram bot from Minecraft",
            aliases=["tgb", "tg"],
            permission="op",
            executor=self.handle_tgbot_command
        )
        
        command_map.register(tgbot_command)
        self.logger.info("Registered /tgbot command")
    
    def handle_tgbot_command(self, sender, args: list) -> bool:
        """Handle /tgbot command execution."""
        if not args:
            sender.send_message("§cUsage: /tgbot <status|reload|broadcast|stats|logs|stop|start|restart|list>")
            return True
        
        subcommand = args[0].lower()
        
        if subcommand == "status":
            return self.cmd_status(sender)
        elif subcommand == "reload":
            return self.cmd_reload(sender)
        elif subcommand == "broadcast":
            if len(args) < 2:
                sender.send_message("§cUsage: /tgbot broadcast <message>")
                return True
            message = " ".join(args[1:])
            return self.cmd_broadcast(sender, message)
        elif subcommand == "stats":
            return self.cmd_stats(sender)
        elif subcommand == "logs":
            n = int(args[1]) if len(args) > 1 else 20
            return self.cmd_logs(sender, n)
        elif subcommand == "stop":
            return self.cmd_stop(sender)
        elif subcommand == "start":
            return self.cmd_start(sender)
        elif subcommand == "restart":
            return self.cmd_restart(sender)
        elif subcommand == "list":
            return self.cmd_list_chats(sender)
        else:
            sender.send_message(f"§cUnknown subcommand: {subcommand}")
            return True
    
    def cmd_status(self, sender) -> bool:
        """Show bot status."""
        if not self.bot:
            sender.send_message("§cBot not initialized")
            return True
        
        status = self.bot.get_status()
        
        sender.send_message("§a=== Telegram Bot Status ===")
        sender.send_message(f"§eStatus: §a{status['status']}")
        sender.send_message(f"§eConnected to: §f@{status['bot_name']}")
        sender.send_message(f"§eActive chats: §f{status['active_chats_count']} (admin group)")
        sender.send_message(f"§eUptime: §f{status['uptime']}")
        sender.send_message(f"§ePending donations: §f{status['pending_donations']}")
        sender.send_message(f"§eTotal revenue: §f{status['total_revenue']:,} RUB")
        sender.send_message(f"§eLast activity: §f{status['last_activity']}")
        
        return True
    
    def cmd_reload(self, sender) -> bool:
        """Reload bot configuration."""
        sender.send_message("§eReloading bot configuration...")
        
        try:
            # Reload config
            from .config import load_dotenv
            load_dotenv(override=True)
            
            sender.send_message("§aConfiguration reloaded!")
        except Exception as e:
            sender.send_message(f"§cError reloading: {str(e)}")
        
        return True
    
    def cmd_broadcast(self, sender, message: str) -> bool:
        """Broadcast message to all Telegram chats."""
        if not self.bot or not self.bot.running:
            sender.send_message("§cBot is not running")
            return True
        
        # Run broadcast in event loop
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(self.bot.broadcast_message(message))
            loop.close()
            
            sender.send_message(f"§aMessage broadcasted to all chats!")
        except Exception as e:
            sender.send_message(f"§cError broadcasting: {str(e)}")
        
        return True
    
    def cmd_stats(self, sender) -> bool:
        """Show donation statistics."""
        from .database import get_donation_stats, get_total_revenue
        
        stats = get_donation_stats()
        revenue = get_total_revenue()
        
        sender.send_message("§a=== Donation Statistics ===")
        sender.send_message(f"§eTotal donations: §f{stats['total']}")
        sender.send_message(f"§ePending: §f{stats['pending']}")
        sender.send_message(f"§eCompleted: §f{stats['completed']}")
        sender.send_message(f"§eCancelled: §f{stats['cancelled']}")
        sender.send_message(f"§eTotal revenue: §f{revenue:,} RUB")
        
        return True
    
    def cmd_logs(self, sender, n: int = 20) -> bool:
        """Show bot logs."""
        if not self.bot:
            sender.send_message("§cBot not initialized")
            return True
        
        logs = self.bot.bot_logs[-n:] if self.bot.bot_logs else ["No logs available"]
        
        sender.send_message(f"§a=== Last {len(logs)} Bot Logs ===")
        for log in logs:
            sender.send_message(f"§f{log}")
        
        return True
    
    def cmd_stop(self, sender) -> bool:
        """Stop the bot."""
        if not self.bot:
            sender.send_message("§cBot not initialized")
            return True
        
        sender.send_message("§eStopping bot...")
        self.stop_bot()
        sender.send_message("§aBot stopped!")
        
        return True
    
    def cmd_start(self, sender) -> bool:
        """Start the bot."""
        if not self.bot:
            sender.send_message("§cBot not initialized")
            return True
        
        if self.bot.running:
            sender.send_message("§eBot is already running")
            return True
        
        sender.send_message("§eStarting bot...")
        self.start_bot_thread()
        sender.send_message("§aBot started!")
        
        return True
    
    def cmd_restart(self, sender) -> bool:
        """Restart the bot."""
        if not self.bot:
            sender.send_message("§cBot not initialized")
            return True
        
        sender.send_message("§eRestarting bot...")
        
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(self.bot.restart())
            loop.close()
            
            sender.send_message("§aBot restarted!")
        except Exception as e:
            sender.send_message(f"§cError restarting: {str(e)}")
        
        return True
    
    def cmd_list_chats(self, sender) -> bool:
        """List active Telegram chats."""
        if not self.bot:
            sender.send_message("§cBot not initialized")
            return True
        
        chats = self.bot.active_chats
        
        if not chats:
            sender.send_message("§eNo active chats")
            return True
        
        sender.send_message("§a=== Active Telegram Chats ===")
        for chat_id, chat_type in chats.items():
            sender.send_message(f"§eID: §f{chat_id} §7({chat_type})")
        
        return True
    
    @event_handler
    def on_player_join(self, event: PlayerJoinEvent):
        """Handle player join event."""
        player = event.player
        self.logger.info(f"Player joined: {player.name}")
        
        # Optionally notify Telegram about player join
        if self.bot and self.bot.running:
            # Could send notification to admin chat
            pass
    
    @event_handler
    def on_player_leave(self, event: PlayerLeaveEvent):
        """Handle player leave event."""
        player = event.player
        self.logger.info(f"Player left: {player.name}")
    
    def start_bot_thread(self):
        """Start Telegram bot in a separate thread."""
        if self.bot_thread and self.bot_thread.is_alive():
            return
        
        def run_bot():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(self.bot.start())
        
        self.bot_thread = threading.Thread(target=run_bot, daemon=True)
        self.bot_thread.start()
        self.logger.info("Bot thread started")
    
    def stop_bot(self):
        """Stop Telegram bot."""
        if self.bot and self.bot.running:
            try:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                loop.run_until_complete(self.bot.stop())
                loop.close()
            except Exception as e:
                self.logger.error(f"Error stopping bot: {e}")
