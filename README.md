# Flora

A clean, multi-server Discord bot project. This repository is the new project; the legacy bot is only a reference for selected business logic.

## Current foundation

- Python 3.11+
- `discord.py` client architecture (not `commands.Bot`)
- No prefix commands and no Slash Commands
- SQLite storage with per-server, per-member records
- Automatic text XP and voice XP progression
- No image rendering, media assets, event/giveaway system, or server-structure creation

## Setup

1. Create a Discord application and bot in the Discord Developer Portal.
2. Enable **Message Content Intent**, **Server Members Intent**, and **Voice States Intent** as required by the enabled automatic systems.
3. Install dependencies: `python -m pip install -r requirements.txt`
4. Copy `.env.example` to `.env` and set `DISCORD_TOKEN`.
5. Run: `python -m flora`

The bot does not read `.env` automatically; export the variables in your hosting environment, or use your host's secret manager.

## Data

SQLite database path defaults to `data/flora.sqlite3` and can be changed with `FLORA_DB_PATH`. Member data is keyed by both guild ID and user ID, preventing cross-server data sharing.

## Project status

This is the initial foundation. Additional features should be designed as independent modules and controlled through interaction-based panels or configuration, not text commands or Slash Commands.