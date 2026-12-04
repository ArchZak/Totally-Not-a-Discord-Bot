import discord

from bot.models import User


def _convert_user(user: discord.Member | discord.User) -> User:
    member_details = None
    if isinstance(user, discord.Member):
        member_details = {
            "nickname": user.nick,
            "roles": [role.id for role in user.roles],
            "user_id": user.id,
            "date_joined": user.joined_at,
        }

    return User(
        user_id=user.id,
        username=user.name,
        discriminator=user.discriminator,
        is_bot=user.bot,
        member_details=member_details,
    )
