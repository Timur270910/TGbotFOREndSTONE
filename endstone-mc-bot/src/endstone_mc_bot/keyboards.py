from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from typing import List, Optional


def get_main_menu_keyboard() -> InlineKeyboardMarkup:
    """Main menu keyboard for Telegram bot."""
    keyboard = [
        [InlineKeyboardButton(text="📋 Список игроков", callback_data="cmd_list")],
        [InlineKeyboardButton(text="🔧 Админ-панель", callback_data="admin_panel")],
        [InlineKeyboardButton(text="💰 Донат", callback_data="donat_menu")],
        [InlineKeyboardButton(text="💵 Баланс", callback_data="balance")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_admin_panel_keyboard() -> InlineKeyboardMarkup:
    """Admin panel keyboard after password verification."""
    keyboard = [
        [InlineKeyboardButton(text="🔧 Управление игроком", callback_data="admin_player")],
        [InlineKeyboardButton(text="📄 Последний лог", callback_data="admin_logs")],
        [InlineKeyboardButton(text="💻 Консоль сервера", callback_data="admin_console")],
        [InlineKeyboardButton(text="💰 Баланс донатов", callback_data="admin_balance")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="main_menu")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_player_management_keyboard() -> InlineKeyboardMarkup:
    """Player management keyboard."""
    keyboard = [
        [InlineKeyboardButton(text="➕ Назначить оператором", callback_data="player_op")],
        [InlineKeyboardButton(text="➖ Снять оператора", callback_data="player_deop")],
        [InlineKeyboardButton(text="❌ Забанить", callback_data="player_ban")],
        [InlineKeyboardButton(text="🗑 Удалить данные", callback_data="player_remove")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="admin_panel")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_donat_menu_keyboard() -> InlineKeyboardMarkup:
    """Donation menu keyboard."""
    keyboard = [
        [InlineKeyboardButton(text="🎁 Киты", callback_data="donat_kits")],
        [InlineKeyboardButton(text="⚔️ Отдельные предметы", callback_data="donat_items")],
        [InlineKeyboardButton(text="🛠️ Услуги", callback_data="donat_services")],
        [InlineKeyboardButton(text="📢 Реклама", callback_data="donat_ads")],
        [InlineKeyboardButton(text="🏷️ Префиксы", callback_data="donat_prefixes")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="main_menu")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_kits_keyboard() -> InlineKeyboardMarkup:
    """Kits selection keyboard."""
    keyboard = [
        [InlineKeyboardButton(text="KIT START - 39 RUB", callback_data="kit_start")],
        [InlineKeyboardButton(text="KIT PRO - 79 RUB", callback_data="kit_pro")],
        [InlineKeyboardButton(text="KIT IMPERATOR - 149 RUB", callback_data="kit_imperator")],
        [InlineKeyboardButton(text="KIT GOD - 199 RUB", callback_data="kit_god")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="donat_menu")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_items_keyboard() -> InlineKeyboardMarkup:
    """Individual items keyboard."""
    keyboard = [
        [InlineKeyboardButton(text="Булава - 299 RUB", callback_data="item_mace")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="donat_menu")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_services_keyboard() -> InlineKeyboardMarkup:
    """Services keyboard."""
    keyboard = [
        [InlineKeyboardButton(text="ТП в любую точку - 30 RUB", callback_data="service_tp")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="donat_menu")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_ads_keyboard() -> InlineKeyboardMarkup:
    """Advertisements keyboard."""
    keyboard = [
        [InlineKeyboardButton(text="Реклама сервера (50 RUB)", callback_data="ad_server_50")],
        [InlineKeyboardButton(text="Реклама сервера (70 RUB)", callback_data="ad_server_70")],
        [InlineKeyboardButton(text="Реклама сервера (90 RUB)", callback_data="ad_server_90")],
        [InlineKeyboardButton(text="Реклама СМП (100 RUB)", callback_data="ad_smp_100")],
        [InlineKeyboardButton(text="Реклама СМП (150 RUB)", callback_data="ad_smp_150")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="donat_menu")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_prefixes_keyboard() -> InlineKeyboardMarkup:
    """Prefixes keyboard grouped by tier."""
    keyboard = [
        [InlineKeyboardButton(text="👑 Группа 1 (199 RUB)", callback_data="prefix_tier1")],
        [InlineKeyboardButton(text="🌟 Группа 2 (99 RUB)", callback_data="prefix_tier2")],
        [InlineKeyboardButton(text="⭐ Группа 3 (49 RUB)", callback_data="prefix_tier3")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="donat_menu")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_prefix_tier1_keyboard() -> InlineKeyboardMarkup:
    """Tier 1 prefixes keyboard."""
    keyboard = [
        [InlineKeyboardButton(text="Император", callback_data="prefix_imperator")],
        [InlineKeyboardButton(text="Флеш", callback_data="prefix_flash")],
        [InlineKeyboardButton(text="Берсерк", callback_data="prefix_berserk")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="donat_prefixes")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_prefix_tier2_keyboard() -> InlineKeyboardMarkup:
    """Tier 2 prefixes keyboard."""
    keyboard = [
        [InlineKeyboardButton(text="Царь", callback_data="prefix_tsar")],
        [InlineKeyboardButton(text="Маг", callback_data="prefix_mag")],
        [InlineKeyboardButton(text="Король", callback_data="prefix_king")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="donat_prefixes")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_prefix_tier3_keyboard() -> InlineKeyboardMarkup:
    """Tier 3 prefixes keyboard."""
    keyboard = [
        [InlineKeyboardButton(text="Мэр", callback_data="prefix_mayor")],
        [InlineKeyboardButton(text="Рыцарь", callback_data="prefix_knight")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="donat_prefixes")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_donation_confirm_keyboard(donation_id: int) -> InlineKeyboardMarkup:
    """Keyboard for donation confirmation in admin chat."""
    keyboard = [
        [InlineKeyboardButton(text="✅ Оформлено", callback_data=f"donate_approve_{donation_id}")],
        [InlineKeyboardButton(text="❌ Отказано", callback_data=f"donate_cancel_{donation_id}")],
        [InlineKeyboardButton(text="📩 Написать игроку", callback_data=f"donate_contact_{donation_id}")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_back_keyboard(callback: str) -> InlineKeyboardMarkup:
    """Simple back button keyboard."""
    keyboard = [
        [InlineKeyboardButton(text="🔙 Назад", callback_data=callback)]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)
