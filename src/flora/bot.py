from __future__ import annotations

import logging
import random
import time

import discord
from discord.ext import tasks

from .config import Settings
from .storage import Storage

log = logging.getLogger("flora")


class FloraClient(discord.Client):
    """Event-driven client without prefix or Slash Command frameworks."""

    def __init__(self, settings: Settings) -> None:
        intents = discord.Intents.default()
        intents.guilds = True
        intents.members = True
        intents.message_content = True
        intents.voice_states = True
        super().__init__(intents=intents)
        self.settings = settings
        self.storage = Storage(settings.database_path, settings.max_level)

    async def setup_hook(self) -> None:
        self.voice_progress.start()
        log.info("Flora background services started")

    async def on_ready(self) -> None:
        if self.user:
            log.info("Connected as %s (%s)", self.user, self.user.id)
        log.info("Connected to %s guild(s)", len(self.guilds))

    async def on_message(self, message: discord.Message) -> None:
        if message.guild is None or message.author.bot:
            return
        previous_level = self.storage.get_member(message.guild.id, message.author.id)["level"]
        stats = self.storage.add_message(
            guild_id=message.guild.id,
            user_id=message.author.id,
            now=time.time(),
            xp=random.randint(self.settings.message_xp_min, self.settings.message_xp_max),
            cooldown=self.settings.message_xp_cooldown,
        )
        if stats["level"] > previous_level:
            await self._announce_level(message.channel, message.author, stats["level"])

    async def _announce_level(self, channel: discord.abc.Messageable, member: discord.abc.User, level: int) -> None:
        try:
            await channel.send(f"مبروك {member.mention}! وصلت إلى المستوى **{level}**.")
        except discord.HTTPException:
            log.warning("Could not send level-up message for user %s", member.id)

    @tasks.loop(minutes=1)
    async def voice_progress(self) -> None:
        for guild in self.guilds:
            for channel in guild.voice_channels:
                if channel == guild.afk_channel:
                    continue
                members = [member for member in channel.members if not member.bot]
                if len(members) < 2:
                    continue
                for member in members:
                    voice = member.voice
                    if voice is None or voice.deaf or voice.self_deaf:
                        continue
                    before = self.storage.get_member(guild.id, member.id)["level"]
                    after = self.storage.add_voice_minute(
                        guild.id, member.id, self.settings.voice_xp_per_minute
                    )
                    if after["level"] > before and guild.system_channel is not None:
                        await self._announce_level(guild.system_channel, member, after["level"])

    @voice_progress.before_loop
    async def before_voice_progress(self) -> None:
        await self.wait_until_ready()

    async def close(self) -> None:
        if self.voice_progress.is_running():
            self.voice_progress.cancel()
        self.storage.close()
        await super().close()
