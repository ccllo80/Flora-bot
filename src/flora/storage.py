from __future__ import annotations

import sqlite3
from pathlib import Path


class Storage:
    """SQLite store with data scoped to a guild and member."""

    def __init__(self, path: Path, max_level: int = 1000) -> None:
        self.path = path
        self.max_level = max_level
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(path)
        self.connection.row_factory = sqlite3.Row
        self.connection.execute("PRAGMA journal_mode=WAL")
        self.connection.execute("PRAGMA foreign_keys=ON")
        self._create_schema()

    def _create_schema(self) -> None:
        with self.connection:
            self.connection.execute(
                """
                CREATE TABLE IF NOT EXISTS member_stats (
                    guild_id INTEGER NOT NULL,
                    user_id INTEGER NOT NULL,
                    messages INTEGER NOT NULL DEFAULT 0,
                    xp INTEGER NOT NULL DEFAULT 0,
                    level INTEGER NOT NULL DEFAULT 1,
                    last_message_xp REAL NOT NULL DEFAULT 0,
                    voice_minutes INTEGER NOT NULL DEFAULT 0,
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    PRIMARY KEY (guild_id, user_id)
                )
                """
            )

    def add_message(self, guild_id: int, user_id: int, now: float, xp: int, cooldown: int) -> dict:
        with self.connection:
            self.connection.execute(
                "INSERT OR IGNORE INTO member_stats (guild_id, user_id) VALUES (?, ?)",
                (guild_id, user_id),
            )
            row = self.connection.execute(
                "SELECT * FROM member_stats WHERE guild_id = ? AND user_id = ?",
                (guild_id, user_id),
            ).fetchone()
            award = now - float(row["last_message_xp"]) >= cooldown
            self.connection.execute(
                "UPDATE member_stats SET messages = messages + 1, updated_at = CURRENT_TIMESTAMP WHERE guild_id = ? AND user_id = ?",
                (guild_id, user_id),
            )
            if award:
                self._add_xp(guild_id, user_id, xp, now)
        return self.get_member(guild_id, user_id)

    def add_voice_minute(self, guild_id: int, user_id: int, xp: int) -> dict:
        with self.connection:
            self.connection.execute(
                "INSERT OR IGNORE INTO member_stats (guild_id, user_id) VALUES (?, ?)",
                (guild_id, user_id),
            )
            self.connection.execute(
                "UPDATE member_stats SET voice_minutes = voice_minutes + 1, updated_at = CURRENT_TIMESTAMP WHERE guild_id = ? AND user_id = ?",
                (guild_id, user_id),
            )
            self._add_xp(guild_id, user_id, xp, None)
        return self.get_member(guild_id, user_id)

    def _add_xp(self, guild_id: int, user_id: int, amount: int, now: float | None) -> None:
        row = self.connection.execute(
            "SELECT xp, level FROM member_stats WHERE guild_id = ? AND user_id = ?",
            (guild_id, user_id),
        ).fetchone()
        xp_total = int(row["xp"]) + max(0, int(amount))
        level = int(row["level"])
        while level < self.max_level:
            needed = 5 * level * level + 50 * level + 100
            if xp_total < needed:
                break
            xp_total -= needed
            level += 1
        if now is None:
            self.connection.execute(
                "UPDATE member_stats SET xp = ?, level = ?, updated_at = CURRENT_TIMESTAMP WHERE guild_id = ? AND user_id = ?",
                (xp_total, level, guild_id, user_id),
            )
        else:
            self.connection.execute(
                "UPDATE member_stats SET xp = ?, level = ?, last_message_xp = ?, updated_at = CURRENT_TIMESTAMP WHERE guild_id = ? AND user_id = ?",
                (xp_total, level, now, guild_id, user_id),
            )

    def get_member(self, guild_id: int, user_id: int) -> dict:
        row = self.connection.execute(
            "SELECT * FROM member_stats WHERE guild_id = ? AND user_id = ?",
            (guild_id, user_id),
        ).fetchone()
        return dict(row) if row else {
            "guild_id": guild_id, "user_id": user_id, "messages": 0,
            "xp": 0, "level": 1, "last_message_xp": 0.0, "voice_minutes": 0,
        }

    def close(self) -> None:
        self.connection.close()
