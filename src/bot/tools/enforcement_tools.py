from datetime import UTC, datetime, timedelta
from typing import Annotated, Literal
from uuid import uuid4

import discord
from pydantic import Field

from bot.app import _client
from bot.internals.services import enforcement_services as enforcement
from bot.internals.services.cases import case_store
from bot.internals.services.users_services import send_direct_message_service

Action = Literal[
    "ban",
    "unban",
    "kick",
    "voice_mute",
    "voice_unmute",
    "timeout",
    "clear_timeout",
    "move",
    "disconnect",
]
Duration = Annotated[int, Field(ge=1, le=40320)]


async def retry_case_notification(case_id: str) -> dict:
    """Send a pending or failed case DM once. Never repeat the moderation action."""
    store = case_store()
    guild = str(_client.discord_bot_guild)
    record = store.get(guild, case_id)
    state = record["dm_status"]
    if (
        record["action_status"] == "applied"
        and state in {"pending", "failed"}
        and store.transition(guild, case_id, "dm_status", state, "sending")
    ):
        try:
            message_id = await send_direct_message_service(
                int(record["member"]),
                f"Moderation case {case_id}: {record['action']}. {record['detail']} Reason: {record['reason']}",
            )
            result = "sent" if message_id else "failed"
        except (discord.Forbidden, discord.NotFound):
            result = "failed"
        except discord.HTTPException as exc:
            result = "failed" if exc.status < 500 else "unknown"
        except Exception:
            result = "unknown"
        store.transition(guild, case_id, "dm_status", "sending", result)
    return store.get(guild, case_id)


async def apply_moderation_action(
    user_id: int,
    action: Action,
    reason: Annotated[str, Field(min_length=1, max_length=450)],
    duration_minutes: Duration | None = None,
    target_channel_id: int | None = None,
) -> dict:
    """Apply one moderation action, record the outcome, and notify the affected member."""
    if (action == "timeout") != (duration_minutes is not None):
        raise ValueError("Provide duration_minutes only for a timeout.")
    if (action == "move") != (target_channel_id is not None):
        raise ValueError("Provide target_channel_id only for a voice move.")
    case_id = uuid4().hex
    guild = str(_client.discord_bot_guild)
    store = case_store()
    detail = ""
    if duration_minutes:
        detail = f"Duration: {duration_minutes} minutes."
    if target_channel_id:
        detail = f"Destination channel: {target_channel_id}."
    store.create(
        dict(
            case_id=case_id,
            guild=guild,
            member=str(user_id),
            action=action,
            reason=reason,
            created=datetime.now(UTC).isoformat(),
            action_status="pending",
            dm_status="pending",
            detail=detail,
        )
    )
    try:
        if action == "unban":
            await enforcement.unban_user_service(user_id)
        elif action == "move":
            await enforcement.move_user_service(user_id, target_channel_id)
        else:
            member = await enforcement.fetch_member(user_id)
            if action == "ban":
                await member.ban(reason=reason)
            elif action == "kick":
                await member.kick(reason=reason)
            elif action in {"voice_mute", "voice_unmute"}:
                await member.edit(mute=action == "voice_mute", reason=reason)
            elif action in {"timeout", "clear_timeout"}:
                await member.timeout(
                    timedelta(minutes=duration_minutes) if duration_minutes else None,
                    reason=reason,
                )
            elif action == "disconnect":
                await member.move_to(None, reason=reason)
    except Exception as exc:
        # A lost response can follow a successful Discord write. Keep the outcome explicit.
        from bot.exceptions import (
            ChannelNotFoundError,
            GuildNotFoundError,
            MemberNotFoundError,
        )

        rejected = isinstance(
            exc, (ChannelNotFoundError, GuildNotFoundError, MemberNotFoundError)
        ) or (isinstance(exc, discord.HTTPException) and exc.status < 500)
        store.transition(
            guild,
            case_id,
            "action_status",
            "pending",
            "failed" if rejected else "unknown",
        )
        store.transition(guild, case_id, "dm_status", "pending", "skipped")
        return store.get(guild, case_id)
    store.transition(guild, case_id, "action_status", "pending", "applied")
    return await retry_case_notification(case_id)


async def get_member_history(
    user_id: int, limit: Annotated[int, Field(ge=1, le=100)] = 20
) -> dict:
    """Return recent cases recorded through this MCP for one member."""
    return dict(
        scope="Moderation cases recorded through this MCP",
        cases=case_store().history(str(_client.discord_bot_guild), str(user_id), limit),
    )


async def mute_user(user_id: int, reason: str | None = None) -> dict:
    """Apply voice mute to a member, record a case, and notify them."""
    return await apply_moderation_action(
        user_id, "voice_mute", reason or "No reason provided"
    )


async def unmute_user(user_id: int, reason: str | None = None) -> dict:
    """Apply voice unmute to a member, record a case, and notify them."""
    return await apply_moderation_action(
        user_id, "voice_unmute", reason or "No reason provided"
    )


async def timeout_user(
    user_id: int, duration_minutes: Duration, reason: str | None = None
) -> dict:
    """Apply timeout to a member, record a case, and notify them."""
    return await apply_moderation_action(
        user_id,
        "timeout",
        reason or "No reason provided",
        duration_minutes=duration_minutes,
    )


async def clear_timeout(user_id: int, reason: str | None = None) -> dict:
    """Apply clear timeout to a member, record a case, and notify them."""
    return await apply_moderation_action(
        user_id, "clear_timeout", reason or "No reason provided"
    )


async def kick_user(user_id: int, reason: str | None = None) -> dict:
    """Apply kick to a member, record a case, and notify them."""
    return await apply_moderation_action(
        user_id, "kick", reason or "No reason provided"
    )


async def ban_user(user_id: int, reason: str | None = None) -> dict:
    """Apply ban to a member, record a case, and notify them."""
    return await apply_moderation_action(user_id, "ban", reason or "No reason provided")


async def unban_user(user_id: int, reason: str | None = None) -> dict:
    """Apply unban to a member, record a case, and notify them."""
    return await apply_moderation_action(
        user_id, "unban", reason or "No reason provided"
    )


async def move_user(
    user_id: int, target_channel_id: int, reason: str | None = None
) -> dict:
    """Apply move to a member, record a case, and notify them."""
    return await apply_moderation_action(
        user_id,
        "move",
        reason or "No reason provided",
        target_channel_id=target_channel_id,
    )


async def disconnect_user(user_id: int, reason: str | None = None) -> dict:
    """Apply disconnect to a member, record a case, and notify them."""
    return await apply_moderation_action(
        user_id, "disconnect", reason or "No reason provided"
    )
