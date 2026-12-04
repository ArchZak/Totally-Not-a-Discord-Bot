import discord
from loguru import logger


class TotallyNotABot(discord.Client):
    """Discord gateway connection for the configured MCP server."""

    def __init__(self, discord_bot_guild: int):
        self.discord_bot_guild = discord_bot_guild
        intents = discord.Intents.default()
        intents.members = True
        intents.message_content = True
        super().__init__(
            intents=intents, allowed_mentions=discord.AllowedMentions.none()
        )

    async def on_ready(self):
        logger.info("Connected to Discord as {}", self.user)
