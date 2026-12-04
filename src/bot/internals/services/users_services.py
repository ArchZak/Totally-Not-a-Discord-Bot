from typing import Optional

import discord

import bot.internals.dto.users_dto as users_dto
from bot.app import _client
from bot.exceptions import MemberNotFoundError
from bot.internals.services.enforcement_services import fetch_member
from bot.models import Embed, User


async def get_user_info_service(user_id: int) -> Optional[User]:
    return users_dto._convert_user(await fetch_member(user_id))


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
