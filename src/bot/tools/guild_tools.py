from typing import Annotated

import discord
from pydantic import AwareDatetime, Field

from bot.app import _client
from bot.exceptions import GuildNotFoundError


def configured_guild() -> discord.Guild:
    guild = _client.get_guild(_client.discord_bot_guild)
    if guild is None:
        raise GuildNotFoundError("Configured Discord server is unavailable.")
    return guild


async def get_server_overview() -> dict:
    """Get the configured server's ID, name, boost tier, and boost count."""
    guild = configured_guild()
    return dict(
        id=str(guild.id),
        name=guild.name,
        boost_tier=guild.premium_tier,
        boost_count=guild.premium_subscription_count,
    )


async def list_custom_emojis() -> list[dict]:
    """List the configured server's custom emojis."""
    return [
        dict(id=str(e.id), name=e.name, animated=e.animated)
        for e in configured_guild().emojis
    ]


def invite_info(invite: discord.Invite) -> dict:
    return dict(
        code=invite.code,
        url=invite.url,
        channel_id=str(invite.channel.id),
        uses=invite.uses,
        max_uses=invite.max_uses,
        expires_at=invite.expires_at,
    )


async def list_invites() -> list[dict]:
    """List the configured server's active invites."""
    return [invite_info(invite) for invite in await configured_guild().invites()]


async def create_invite(
    channel_id: int,
    max_age_seconds: Annotated[int, Field(ge=0, le=604800)] = 86400,
    max_uses: Annotated[int, Field(ge=0, le=100)] = 1,
) -> dict:
    """Create a channel invite. Zero removes the corresponding time or use limit."""
    channel = configured_guild().get_channel(channel_id)
    if not isinstance(
        channel, (discord.TextChannel, discord.VoiceChannel, discord.StageChannel)
    ):
        raise ValueError(
            "Select a text, voice, or stage channel in the configured server."
        )
    return invite_info(
        await channel.create_invite(max_age=max_age_seconds, max_uses=max_uses)
    )


async def revoke_invite(code: str) -> None:
    """Revoke an invite belonging to the configured server."""
    for invite in await configured_guild().invites():
        if invite.code == code:
            await invite.delete()
            return
    raise ValueError("Invite not found in the configured server.")


def event_info(event: discord.ScheduledEvent) -> dict:
    return dict(
        id=str(event.id),
        name=event.name,
        description=event.description,
        start_time=event.start_time,
        end_time=event.end_time,
        status=event.status.name,
        channel_id=str(event.channel_id) if event.channel_id else None,
        location=event.location,
    )


async def list_scheduled_events() -> list[dict]:
    """List scheduled events in the configured server."""
    return [
        event_info(event) for event in await configured_guild().fetch_scheduled_events()
    ]


async def create_scheduled_event(
    name: str,
    start_time: AwareDatetime,
    channel_id: int | None = None,
    location: str | None = None,
    end_time: AwareDatetime | None = None,
    description: str | None = None,
) -> dict:
    """Schedule a voice or stage event, or an external event with a location and end time."""
    guild = configured_guild()
    if bool(location) == (channel_id is not None):
        raise ValueError("Supply either a channel ID or an external location.")
    if end_time and end_time <= start_time:
        raise ValueError("End time must follow start time.")
    options = dict(
        name=name, start_time=start_time, privacy_level=discord.PrivacyLevel.guild_only
    )
    if description is not None:
        options["description"] = description
    if end_time:
        options["end_time"] = end_time
    if location:
        if not end_time:
            raise ValueError("An external event requires an end time.")
        options.update(location=location, entity_type=discord.EntityType.external)
    else:
        channel = guild.get_channel(channel_id)
        if not isinstance(channel, (discord.VoiceChannel, discord.StageChannel)):
            raise ValueError(
                "Choose a voice or stage channel in the configured server."
            )
        options["channel"] = channel
    return event_info(await guild.create_scheduled_event(**options))


async def edit_scheduled_event(
    event_id: int,
    name: str | None = None,
    start_time: AwareDatetime | None = None,
    end_time: AwareDatetime | None = None,
    description: str | None = None,
) -> dict:
    """Update an event's name, times, or description."""
    event = await configured_guild().fetch_scheduled_event(event_id)
    changes = {
        k: v
        for k, v in dict(
            name=name, start_time=start_time, end_time=end_time, description=description
        ).items()
        if v is not None
    }
    if not changes:
        raise ValueError("Provide at least one event field to edit.")
    return event_info(await event.edit(**changes))


async def cancel_scheduled_event(event_id: int) -> None:
    """Cancel a scheduled event in the configured server."""
    event = await configured_guild().fetch_scheduled_event(event_id)
    await event.cancel()


async def duplicate_category(
    category_id: int, name: str, include_channels: bool = True
) -> dict:
    """Clone category permissions and optionally child channels in display order. Report partial copies."""
    source = configured_guild().get_channel(category_id)
    if not isinstance(source, discord.CategoryChannel):
        raise ValueError("Category not found in the configured server.")
    target = await source.clone(name=name)
    result = dict(category_id=str(target.id), channel_ids=[], complete=True)
    if include_channels:
        for child in source.channels:
            try:
                clone = await child.clone()
                result["channel_ids"].append(str(clone.id))
                await clone.move(
                    end=True, category=target, sync_permissions=child.permissions_synced
                )
            except discord.HTTPException as error:
                result.update(
                    complete=False,
                    failed_source_channel_id=str(child.id),
                    discord_status=error.status,
                )
                break
    return result
