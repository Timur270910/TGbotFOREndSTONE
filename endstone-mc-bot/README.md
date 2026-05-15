# 🤖 EndStone Minecraft Telegram Bot Plugin

A comprehensive Telegram bot plugin for Minecraft Bedrock servers running on EndStone. This plugin provides full server management, donation handling, and admin panel functionality through Telegram.

## 📋 Features

- **Telegram Bot Integration** - Full-featured bot using aiogram 3.x
- **RCON Server Management** - Execute server commands remotely
- **Donation System** - Complete donation workflow with admin approval
- **Admin Panel** - Player management, console access, logs viewing
- **Minecraft Commands** - Control the bot from within the game
- **SQLite Database** - Persistent storage for donations and statistics
- **Event Handling** - Player join/leave notifications

## 📁 Project Structure

```
endstone-mc-bot/
├── pyproject.toml              # Package metadata and dependencies
├── .env                        # Configuration (tokens, passwords)
├── README.md                   # This file
└── src/
    └── endstone_mc_bot/        # Python package
        ├── __init__.py         # Package initialization
        ├── plugin.py           # Main EndStone plugin class
        ├── bot.py              # Telegram bot implementation
        ├── database.py         # SQLite database operations
        ├── rcon.py             # RCON client for server commands
        ├── config.py           # Configuration loader
        └── keyboards.py        # Telegram inline keyboards
```

## ⚙️ Installation

### 1. Prerequisites

- EndStone server (v0.11+)
- Python 3.8+
- Telegram Bot Token (from @BotFather)
- RCON enabled on your Minecraft server

### 2. Install Dependencies

```bash
cd endstone-mc-bot
pip install -e .
```

Or install manually:

```bash
pip install endstone>=0.11.0 aiogram>=3.0.0 python-dotenv>=1.0.0 aiorcon>=0.1.0
```

### 3. Configure Environment

Edit the `.env` file with your settings:

```env
# Telegram Bot Configuration
TELEGRAM_BOT_TOKEN=your_bot_token_here
ADMIN_PANEL_PASSWORD=secret123
ADMIN_CHAT_ID=-1001234567890

# RCON Configuration
RCON_HOST=localhost
RCON_PORT=25575
RCON_PASSWORD=rcon_password_here

# Server Configuration
SERVER_NAME=My Minecraft Server
```

### 4. Enable RCON on Server

Make sure your `server.properties` has:

```properties
enable-rcon=true
rcon.port=25575
rcon.password=your_rcon_password
```

### 5. Install Plugin

Copy the plugin to your EndStone plugins directory:

```bash
# Build the package
pip install build
python -m build

# Or simply copy the source folder
cp -r src/endstone_mc_bot /path/to/endstone/plugins/
```

## 🎮 Usage

### Telegram Bot Commands

| Command | Description |
|---------|-------------|
| `/start` | Start the bot and show main menu |
| `/list` | Show online players |
| `/panel <password>` | Access admin panel |
| `/donat` | Open donation shop |
| `/balance` | View total donation revenue (admins only) |

### Minecraft Commands

| Command | Description | Permission |
|---------|-------------|------------|
| `/tgbot status` | Show bot status | op |
| `/tgbot reload` | Reload configuration | op |
| `/tgbot broadcast <msg>` | Send message to all chats | op |
| `/tgbot stats` | Show donation statistics | op |
| `/tgbot logs [N]` | Show last N log entries | op |
| `/tgbot stop` | Stop the bot | op |
| `/tgbot start` | Start the bot | op |
| `/tgbot restart` | Restart the bot | op |
| `/tgbot list` | List active chats | op |

Aliases: `/tgb`, `/tg`

### Example: Bot Status Output

```
=== Telegram Bot Status ===
Status: ONLINE
Connected to: @MinecraftServerBot
Active chats: 3 (1 admin group, 2 private)
Uptime: 2d 14h 23m
Pending donations: 2
Total revenue: 12,490 RUB
Last activity: 2024-01-15 14:30:22
```

## 💰 Donation System

### Available Items

#### Kits (Наборы предметов)
- KIT START — 39 RUB
- KIT PRO — 79 RUB
- KIT IMPERATOR — 149 RUB
- KIT GOD — 199 RUB

#### Individual Items
- Булава (Mace) — 299 RUB

#### Services
- Teleport to any location — 30 RUB

#### Advertisements
- Server advertisement — 50-90 RUB
- SMP advertisement — 100-150 RUB

#### Prefixes
- Tier 1 (Император, Флеш, Берсерк) — 199 RUB
- Tier 2 (Царь, Маг, Король) — 99 RUB
- Tier 3 (Мэр, Рыцарь) — 49 RUB

### Donation Workflow

1. User selects item in Telegram bot
2. Enters Minecraft nickname
3. Bot sends application to admin chat
4. Admin approves/rejects with inline buttons
5. Upon approval, revenue is updated in database
6. Admin manually gives items in-game

## 🔧 Admin Panel Features

After entering the admin password via `/panel`:

- **Player Management**
  - Grant operator status
  - Remove operator status
  - Ban player
  - Remove player data

- **Server Console**
  - Execute any command via RCON
  - View command output

- **Logs**
  - View latest bot logs
  - Export log files

- **Statistics**
  - Total revenue
  - Donation counts by status

## 🗄️ Database Schema

### donations table
```sql
CREATE TABLE donations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    mc_nick TEXT NOT NULL,
    item TEXT NOT NULL,
    price INTEGER NOT NULL,
    status TEXT DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
```

### total_revenue table
```sql
CREATE TABLE total_revenue (
    id INTEGER PRIMARY KEY,
    total INTEGER DEFAULT 0
)
```

## 🔐 Security Notes

1. **Never commit `.env`** - Keep tokens and passwords secret
2. **Change default password** - Update `ADMIN_PANEL_PASSWORD`
3. **Restrict RCON access** - Use firewall rules
4. **Use HTTPS for RCON** - If supported by your server
5. **Validate admin IDs** - Implement proper Telegram user validation

## 🐛 Troubleshooting

### Bot doesn't start
- Check `TELEGRAM_BOT_TOKEN` in `.env`
- Verify internet connection
- Check bot is not banned by Telegram

### RCON connection failed
- Verify RCON is enabled in `server.properties`
- Check `RCON_HOST`, `RCON_PORT`, `RCON_PASSWORD`
- Ensure firewall allows RCON port

### Commands not working
- Verify you have operator status
- Check command permissions
- Review plugin load order

### Donations not saving
- Check database file permissions
- Verify SQLite is available
- Check disk space

## 📚 API Reference

- [EndStone Documentation](https://endstone.dev/stable/tutorials/create-your-first-plugin/)
- [Command Registration](https://endstone.readthedocs.io/en/stable/tutorials/register-commands/)
- [Python Example Plugin](https://github.com/EndstoneMC/python-example-plugin)
- [Aiogram Documentation](https://docs.aiogram.dev/)

## 📝 License

This project is provided as-is for educational purposes.

## 🤝 Support

For issues and feature requests, please check:
- EndStone Discord community
- GitHub Issues (if applicable)
- Plugin documentation

---

**Version:** 1.0.0  
**API Version:** 0.11  
**Author:** MCBotPlugin Team
