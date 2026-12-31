from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class Settings:
    token: str
    database_path: Path
    log_level: str
    message_xp_min: int = 15
    message_xp_max: int = 25
    message_xp_cooldown: int = 45
    voice_xp_per_minute: int = 6
    max_level: int = 1000

    @classmethod
    def from_env(cls) -> "Settings":
        token = os.getenv("DISCORD_TOKEN", "").strip()
        raw_path = os.getenv("FLORA_DB_PATH", "data/flora.sqlite3").strip()
        log_level = os.getenv("FLORA_LOG_LEVEL", "INFO").upper()
        return cls(token=token, database_path=Path(raw_path), log_level=log_level)
