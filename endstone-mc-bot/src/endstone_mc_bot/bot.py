import asyncio
import logging
from datetime import datetime
from typing import Optional, Dict, Any
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command, CommandStart
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from .config import (
    TELEGRAM_BOT_TOKEN, ADMIN_PANEL_PASSWORD, ADMIN_CHAT_ID,
    RCON_HOST, RCON_PORT, RCON_PASSWORD, SERVER_NAME, BOT_LOG_FILE
)
from .keyboards import (
    get_main_menu_keyboard, get_admin_panel_keyboard,
    get_player_management_keyboard, get_donat_menu_keyboard,
    get_kits_keyboard, get_items_keyboard, get_services_keyboard,
    get_ads_keyboard, get_prefixes_keyboard,
    get_prefix_tier1_keyboard, get_prefix_tier2_keyboard, get_prefix_tier3_keyboard,
    get_donation_confirm_keyboard, get_back_keyboard
)
from .database import (
    init_database, add_donation, update_donation_status,
    get_total_revenue, get_donation_stats, get_pending_donations
)
from .rcon import RCONHandler


# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(BOT_LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class Form(StatesGroup):
    """Form states for user input."""
    admin_password = State()
    player_nick = State()
    donation_nick = State()
    console_command = State()
    custom_message = State()


class TelegramBot:
    """Telegram bot handler class."""
    
    def __init__(self, plugin_instance=None):
        self.bot: Optional[Bot] = None
        self.dp: Optional[Dispatcher] = None
        self.running = False
        self.plugin = plugin_instance
        self.rcon: Optional[RCONHandler] = None
        self.start_time: Optional[datetime] = None
        self.active_chats: Dict[int, str] = {}  # chat_id -> type
        self.bot_logs: list = []
        
        # Donation state
        self.pending_donations: Dict[int, dict] = {}  # user_id -> donation data
        
        if TELEGRAM_BOT_TOKEN:
            self._setup_bot()
            init_database()
    
    def _setup_bot(self):
        """Setup bot and dispatcher."""
        try:
            self.bot = Bot(token=TELEGRAM_BOT_TOKEN)
            self.dp = Dispatcher()
            self._register_handlers()
            logger.info("Telegram bot initialized")
        except Exception as e:
            logger.error(f"Failed to initialize bot: {e}")
    
    def _register_handlers(self):
        """Register all message and callback handlers."""
        # Commands
        self.dp.message.register(self.cmd_start, CommandStart())
        self.dp.message.register(self.cmd_list, Command("list"))
        self.dp.message.register(self.cmd_panel, Command("panel"))
        self.dp.message.register(self.cmd_donat, Command("donat"))
        self.dp.message.register(self.cmd_balance, Command("balance"))
        
        # Password input
        self.dp.message.register(self.handle_password_input, Form.admin_password)
        self.dp.message.register(self.handle_player_nick, Form.player_nick)
        self.dp.message.register(self.handle_donation_nick, Form.donation_nick)
        self.dp.message.register(self.handle_console_command, Form.console_command)
        
        # Callbacks
        self.dp.callback_query.register(self.handle_callback)
    
    async def start(self):
        """Start the bot."""
        if not self.bot or not self.dp:
            logger.error("Bot not initialized")
            return
        
        if self.running:
            logger.warning("Bot already running")
            return
        
        try:
            # Initialize RCON
            self.rcon = RCONHandler(RCON_HOST, RCON_PORT, RCON_PASSWORD)
            await self.rcon.connect()
            
            self.running = True
            self.start_time = datetime.now()
            
            # Delete webhook and start polling
            await self.bot.delete_webhook()
            await self.dp.start_polling(self.bot)
            logger.info("Telegram bot started")
        except Exception as e:
            logger.error(f"Failed to start bot: {e}")
            self.running = False
    
    async def stop(self):
        """Stop the bot."""
        if not self.running:
            return
        
        try:
            self.running = False
            if self.dp and self.bot:
                await self.dp.stop_polling()
            if self.rcon:
                await self.rcon.disconnect()
            if self.bot:
                await self.bot.close()
            logger.info("Telegram bot stopped")
        except Exception as e:
            logger.error(f"Error stopping bot: {e}")
    
    async def restart(self):
        """Restart the bot."""
        await self.stop()
        await asyncio.sleep(1)
        self._setup_bot()
        await self.start()
    
    def log_action(self, message: str):
        """Log an action to bot logs."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {message}"
        self.bot_logs.append(log_entry)
        # Keep only last 100 entries
        if len(self.bot_logs) > 100:
            self.bot_logs = self.bot_logs[-100:]
        logger.info(message)
    
    def get_uptime(self) -> str:
        """Get bot uptime string."""
        if not self.start_time:
            return "0d 0h 0m"
        
        delta = datetime.now() - self.start_time
        days = delta.days
        hours = delta.seconds // 3600
        minutes = (delta.seconds % 3600) // 60
        
        return f"{days}d {hours}h {minutes}m"
    
    def get_status(self) -> dict:
        """Get bot status information."""
        stats = get_donation_stats()
        revenue = get_total_revenue()
        
        return {
            'status': 'ONLINE' if self.running else 'OFFLINE',
            'bot_name': self.bot.username if self.bot and self.running else 'N/A',
            'active_chats_count': len(self.active_chats),
            'uptime': self.get_uptime(),
            'pending_donations': stats['pending'],
            'total_revenue': revenue,
            'last_activity': self.bot_logs[-1] if self.bot_logs else 'N/A'
        }
    
    # ==================== COMMAND HANDLERS ====================
    
    async def cmd_start(self, message: Message):
        """Handle /start command."""
        self.log_action(f"User {message.from_user.id} started bot")
        await message.answer(
            f"👋 Добро пожаловать в бот сервера {SERVER_NAME}!\n\n"
            f"Используйте кнопки ниже для управления:",
            reply_markup=get_main_menu_keyboard()
        )
    
    async def cmd_list(self, message: Message):
        """Handle /list command - show online players."""
        self.log_action(f"User {message.from_user.id} requested player list")
        
        if self.plugin and self.plugin.server:
            players = self.plugin.server.get_players()
            player_names = [player.name for player in players]
            
            if player_names:
                players_str = ", ".join(player_names)
                await message.answer(
                    f"🎮 **Игроки онлайн ({len(player_names)}):**\n{players_str}",
                    parse_mode="Markdown"
                )
            else:
                await message.answer("🎮 Сейчас нет игроков онлайн")
        else:
            await message.answer("⚠️ Сервер недоступен")
    
    async def cmd_panel(self, message: Message, state: FSMContext):
        """Handle /panel command - admin panel."""
        await message.answer("🔐 Введите пароль админ-панели:")
        await state.set_state(Form.admin_password)
    
    async def cmd_donat(self, message: Message, state: FSMContext):
        """Handle /donat command - donation menu."""
        self.log_action(f"User {message.from_user.id} opened donation menu")
        await message.answer(
            "💰 **Магазин доната**\n\nВыберите категорию:",
            reply_markup=get_donat_menu_keyboard(),
            parse_mode="Markdown"
        )
    
    async def cmd_balance(self, message: Message):
        """Handle /balance command - show total revenue."""
        # Check if admin (simplified check)
        if str(message.from_user.id) != ADMIN_CHAT_ID.lstrip('-'):
            # In production, implement proper admin check
            pass
        
        revenue = get_total_revenue()
        await message.answer(
            f"💰 **ОБЩАЯ ВЫРУЧКА С ДОНАТОВ**\n\n"
            f"📆 За всё время: {revenue:,} RUB\n"
            f"⭐ В звёздах: {revenue:,} ★",
            parse_mode="Markdown"
        )
    
    # ==================== FORM HANDLERS ====================
    
    async def handle_password_input(self, message: Message, state: FSMContext):
        """Handle admin password input."""
        password = message.text.strip()
        
        if password == ADMIN_PANEL_PASSWORD:
            self.log_action(f"User {message.from_user.id} entered admin panel")
            await message.answer(
                "✅ Доступ разрешён!\n\nВыберите действие:",
                reply_markup=get_admin_panel_keyboard()
            )
        else:
            await message.answer("❌ Неверный пароль!")
        
        await state.clear()
    
    async def handle_player_nick(self, message: Message, state: FSMContext):
        """Handle player nickname input for management."""
        nick = message.text.strip()
        data = await state.get_data()
        action = data.get('action')
        
        if self.rcon and self.rcon.connected:
            if action == 'op':
                result = await self.rcon.execute(f"op {nick}")
                await message.answer(f"✅ Игрок {nick} назначен оператором\nОтвет: {result}")
            elif action == 'deop':
                result = await self.rcon.execute(f"deop {nick}")
                await message.answer(f"✅ Игрок {nick} снят с оператора\nОтвет: {result}")
            elif action == 'ban':
                result = await self.rcon.execute(f"ban {nick}")
                await message.answer(f"✅ Игрок {nick} забанен\nОтвет: {result}")
            elif action == 'remove':
                # Note: Actual player data removal depends on server implementation
                await message.answer(f"⚠️ Данные игрока {nick} требуют ручного удаления")
        else:
            await message.answer("❌ Ошибка подключения к серверу")
        
        await state.clear()
    
    async def handle_donation_nick(self, message: Message, state: FSMContext):
        """Handle nickname input for donation."""
        nick = message.text.strip()
        data = await state.get_data()
        
        item_name = data.get('item_name', 'Unknown')
        price = data.get('price', 0)
        user_id = message.from_user.id
        username = message.from_user.username or 'N/A'
        
        # Create donation
        donation_id = add_donation(user_id, nick, item_name, price)
        
        self.log_action(f"Donation created: {item_name} for {nick} by {username}")
        
        # Send to admin chat
        if ADMIN_CHAT_ID:
            donation_msg = (
                f"🧾 **НОВАЯ ЗАЯВКА НА ДОНАТ**\n\n"
                f"👤 Игрок: @{username} (ID: {user_id})\n"
                f"🆔 Ник в MC: {nick}\n"
                f"📦 Товар: {item_name}\n"
                f"💰 Сумма: {price} RUB\n"
                f"⭐ Оплата: звёздами / рубли\n"
                f"📅 Время: {datetime.now().strftime('%d.%m.%Y %H:%M')}"
            )
            
            try:
                await self.bot.send_message(
                    ADMIN_CHAT_ID,
                    donation_msg,
                    reply_markup=get_donation_confirm_keyboard(donation_id),
                    parse_mode="Markdown"
                )
            except Exception as e:
                logger.error(f"Failed to send donation to admin chat: {e}")
        
        await message.answer(
            f"✅ Заявка оформлена!\n\n"
            f"Товар: {item_name}\n"
            f"Сумма: {price} RUB\n"
            f"Игрок: {nick}\n\n"
            f"Ожидайте подтверждения от администрации."
        )
        
        await state.clear()
    
    async def handle_console_command(self, message: Message, state: FSMContext):
        """Handle console command input."""
        command = message.text.strip()
        
        if self.rcon and self.rcon.connected:
            result = await self.rcon.execute(command)
            await message.answer(f"💻 **Результат:**\n```\n{result}\n```", parse_mode="Markdown")
        else:
            await message.answer("❌ Ошибка подключения к серверу")
        
        await state.clear()
    
    # ==================== CALLBACK HANDLERS ====================
    
    async def handle_callback(self, callback: CallbackQuery):
        """Handle all callback queries."""
        data = callback.data
        
        # Main menu
        if data == 'main_menu':
            await callback.message.edit_text(
                "📋 Главное меню:",
                reply_markup=get_main_menu_keyboard()
            )
        
        # Admin panel
        elif data == 'admin_panel':
            await callback.message.answer("🔐 Введите пароль админ-панели:")
            await callback.message.chat.get_bot().state.set_state(callback.from_user.id, Form.admin_password)
        
        elif data == 'admin_player':
            await callback.message.edit_text(
                "🔧 Управление игроком\n\nВведите ник игрока:",
                reply_markup=get_player_management_keyboard()
            )
            # Store that we're waiting for player management
            # This is simplified - in production use proper FSM
        
        elif data == 'admin_logs':
            logs = "\n".join(self.bot_logs[-20:]) if self.bot_logs else "Нет логов"
            await callback.message.answer(f"📄 **Последние логи:**\n```\n{logs}\n```", parse_mode="Markdown")
        
        elif data == 'admin_console':
            await callback.message.answer("💻 Введите команду для выполнения:")
            # Would need FSM state here
        
        elif data == 'admin_balance':
            revenue = get_total_revenue()
            await callback.message.answer(
                f"💰 **Баланс донатов:**\n{revenue:,} RUB",
                parse_mode="Markdown"
            )
        
        # Donation menu
        elif data == 'donat_menu':
            await callback.message.edit_text(
                "💰 **Магазин доната**\n\nВыберите категорию:",
                reply_markup=get_donat_menu_keyboard(),
                parse_mode="Markdown"
            )
        
        elif data == 'donat_kits':
            await callback.message.edit_text(
                "🎁 **Киты (наборы предметов)**\n\nВыберите кит:",
                reply_markup=get_kits_keyboard()
            )
        
        elif data == 'donat_items':
            await callback.message.edit_text(
                "⚔️ **Отдельные предметы**\n\nВыберите предмет:",
                reply_markup=get_items_keyboard()
            )
        
        elif data == 'donat_services':
            await callback.message.edit_text(
                "🛠️ **Услуги**\n\nВыберите услугу:",
                reply_markup=get_services_keyboard()
            )
        
        elif data == 'donat_ads':
            await callback.message.edit_text(
                "📢 **Реклама**\n\nВыберите тип рекламы:",
                reply_markup=get_ads_keyboard()
            )
        
        elif data == 'donat_prefixes':
            await callback.message.edit_text(
                "🏷️ **Префиксы**\n\nВыберите группу:",
                reply_markup=get_prefixes_keyboard()
            )
        
        # Prefix tiers
        elif data == 'prefix_tier1':
            await callback.message.edit_text(
                "👑 **Группа 1 (199 RUB)**\n\nВыберите префикс:",
                reply_markup=get_prefix_tier1_keyboard()
            )
        
        elif data == 'prefix_tier2':
            await callback.message.edit_text(
                "🌟 **Группа 2 (99 RUB)**\n\nВыберите префикс:",
                reply_markup=get_prefix_tier2_keyboard()
            )
        
        elif data == 'prefix_tier3':
            await callback.message.edit_text(
                "⭐ **Группа 3 (49 RUB)**\n\nВыберите префикс:",
                reply_markup=get_prefix_tier3_keyboard()
            )
        
        # Kit selections
        elif data.startswith('kit_'):
            kits = {
                'kit_start': ('KIT START', 39),
                'kit_pro': ('KIT PRO', 79),
                'kit_imperator': ('KIT IMPERATOR', 149),
                'kit_god': ('KIT GOD', 199)
            }
            if data in kits:
                item_name, price = kits[data]
                await self.process_donation_selection(callback, item_name, price)
        
        # Item selections
        elif data == 'item_mace':
            await self.process_donation_selection(callback, 'Булава', 299)
        
        # Service selections
        elif data == 'service_tp':
            await self.process_donation_selection(callback, 'ТП в любую точку', 30)
        
        # Ad selections
        elif data.startswith('ad_'):
            ads = {
                'ad_server_50': ('Реклама сервера', 50),
                'ad_server_70': ('Реклама сервера', 70),
                'ad_server_90': ('Реклама сервера', 90),
                'ad_smp_100': ('Реклама СМП', 100),
                'ad_smp_150': ('Реклама СМП', 150)
            }
            if data in ads:
                item_name, price = ads[data]
                await self.process_donation_selection(callback, item_name, price)
        
        # Prefix selections
        elif data.startswith('prefix_'):
            prefixes = {
                'prefix_imperator': ('Префикс: Император', 199),
                'prefix_flash': ('Префикс: Флеш', 199),
                'prefix_berserk': ('Префикс: Берсерк', 199),
                'prefix_tsar': ('Префикс: Царь', 99),
                'prefix_mag': ('Префикс: Маг', 99),
                'prefix_king': ('Префикс: Король', 99),
                'prefix_mayor': ('Префикс: Мэр', 49),
                'prefix_knight': ('Префикс: Рыцарь', 49)
            }
            if data in prefixes:
                item_name, price = prefixes[data]
                await self.process_donation_selection(callback, item_name, price)
        
        # Donation approval/cancel
        elif data.startswith('donate_approve_'):
            donation_id = int(data.split('_')[-1])
            update_donation_status(donation_id, 'completed')
            await callback.message.edit_text(
                callback.message.text + "\n\n✅ **СТАТУС: ОФОРМЛЕНО**",
                parse_mode="Markdown"
            )
            await callback.answer("Заявка одобрена!")
        
        elif data.startswith('donate_cancel_'):
            donation_id = int(data.split('_')[-1])
            update_donation_status(donation_id, 'cancelled')
            await callback.message.edit_text(
                callback.message.text + "\n\n❌ **СТАТУС: ОТКАЗАНО**",
                parse_mode="Markdown"
            )
            await callback.answer("Заявка отклонена!")
        
        elif data.startswith('donate_contact_'):
            await callback.answer("Откройте ЛС с игроком для связи", show_alert=True)
        
        # Player management actions
        elif data in ['player_op', 'player_deop', 'player_ban', 'player_remove']:
            action_map = {
                'player_op': 'op',
                'player_deop': 'deop',
                'player_ban': 'ban',
                'player_remove': 'remove'
            }
            action = action_map.get(data)
            await callback.message.answer(f"Введите ник игрока для действия: {action}")
            # Would need to store action in FSM state
        
        await callback.answer()
    
    async def process_donation_selection(self, callback: CallbackQuery, item_name: str, price: int):
        """Process donation item selection."""
        await callback.message.answer(
            f"🎁 Товар: {item_name}, {price} RUB\n\n"
            f"Введите ник игрока, кому выдаём:"
        )
        # Store donation data in state
        await callback.message.chat.get_bot().state.update_data(
            callback.from_user.id,
            item_name=item_name,
            price=price
        )
    
    async def broadcast_message(self, message: str):
        """Broadcast message to all active chats."""
        if not self.bot or not self.running:
            return
        
        for chat_id in self.active_chats.keys():
            try:
                await self.bot.send_message(chat_id, f"📢 **[Server]** {message}")
            except Exception as e:
                logger.error(f"Failed to broadcast to {chat_id}: {e}")
        
        self.log_action(f"Broadcasted message to {len(self.active_chats)} chats")
