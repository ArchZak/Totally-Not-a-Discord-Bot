from typing import Optional

import discord

import bot.internals.dto.users_dto as users_dto
from bot.app import _client
from bot.exceptions import GuildNotFoundError, MemberNotFoundError
from bot.models import Embed, User


async def get_user_info_service(user_id: int) -> Optional[User]:
    guild = _client.get_guild(_client.discord_bot_guild)
    if not guild:
        raise GuildNotFoundError("Target guild not found or bot is not in it.")

    member = guild.get_member(user_id)
    if not member:
        try:
            member = await guild.fetch_member(user_id)
        except discord.NotFound:
            pass

    if member:
        return users_dto._convert_user(member)

    # Fallback to user if not in guild
    try:
        user = await _client.fetch_user(user_id)
        return users_dto._convert_user(user)
    except discord.NotFound:
        raise MemberNotFoundError(f"User with ID {user_id} not found.")


async def send_direct_message_service(user_id: int, message: str) -> Optional[int]:
    try:
        user = await _client.fetch_user(user_id)
        if not user.dm_channel:
            await user.create_dm()
        sent_message = await user.dm_channel.send(message)
        return sent_message.id
    except discord.NotFound:
        raise MemberNotFoundError(f"User with ID {user_id} not found.")
    except discord.Forbidden:
        # Cannot send DM
        return None


async def send_direct_message_with_embed_service(
    user_id: int, content: str, embed: Embed
) -> Optional[int]:
    try:
        user = await _client.fetch_user(user_id)
        if not user.dm_channel:
            await user.create_dm()

        discord_embed = discord.Embed.from_dict(
            embed.model_dump(mode="json", exclude_none=True)
        )
        sent_message = await user.dm_channel.send(content, embed=discord_embed)
        return sent_message.id
    except discord.NotFound:
        raise MemberNotFoundError(f"User with ID {user_id} not found.")
    except discord.Forbidden:
        return None
