import discord

from bot.models import Category, Channel


def _convert_category(category: discord.CategoryChannel) -> Category:
    return Category(
        name=category.name,
        category_id=category.id,
        is_private=category.overwrites_for(category.guild.default_role).view_channel
        is False,
        allowed_role_ids=[
            role.id
            for role, overwrite in category.overwrites.items()
            if isinstance(role, discord.Role) and overwrite.view_channel is True
        ],
        channels=[
            Channel(
                name=channel.name,
                channel_id=channel.id,
                channel_description=channel.topic
                if isinstance(channel, discord.TextChannel)
                else None,
                channel_type=(
                    "text"
                    if isinstance(channel, discord.TextChannel)
                    else "voice"
                    if isinstance(channel, discord.VoiceChannel)
                    else "forum"
                    if isinstance(channel, discord.ForumChannel)
                    else "unknown"
                ),
            )
            for channel in category.channels
        ],
    )
