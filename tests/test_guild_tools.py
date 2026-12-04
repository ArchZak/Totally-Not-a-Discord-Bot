from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import discord
import pytest

from bot.tools import guild_tools as tools


@pytest.mark.asyncio
async def test_invite_lifecycle(monkeypatch):
    channel = MagicMock(spec=discord.TextChannel)
    invite = SimpleNamespace(
        code="test",
        url="test-url",
        channel=channel,
        uses=0,
        max_uses=3,
        expires_at=None,
        delete=AsyncMock(),
    )
    channel.create_invite = AsyncMock(return_value=invite)
    guild = MagicMock()
    guild.get_channel.return_value = channel
    guild.invites = AsyncMock(return_value=[invite])
    monkeypatch.setattr(tools, "configured_guild", lambda: guild)
    created = await tools.create_invite(1, 900, 3)
    channel.create_invite.assert_awaited_once_with(max_age=900, max_uses=3)
    assert await tools.list_invites() == [created]
    with pytest.raises(ValueError):
        await tools.revoke_invite("another-guild")
    invite.delete.assert_not_awaited()
    await tools.revoke_invite("test")
    invite.delete.assert_awaited_once()


@pytest.mark.asyncio
async def test_external_event_lifecycle(monkeypatch):
    start = datetime.now(UTC) + timedelta(days=1)
    end = start + timedelta(hours=1)
    event = SimpleNamespace(
        id=1,
        name="Meetup",
        description="",
        start_time=start,
        end_time=end,
        status=discord.EventStatus.scheduled,
        channel_id=None,
        location="Library",
        edit=AsyncMock(),
        cancel=AsyncMock(),
    )
    event.edit.return_value = event
    guild = MagicMock()
    guild.create_scheduled_event = AsyncMock(return_value=event)
    guild.fetch_scheduled_events = AsyncMock(return_value=[event])
    guild.fetch_scheduled_event = AsyncMock(return_value=event)
    monkeypatch.setattr(tools, "configured_guild", lambda: guild)
    with pytest.raises(ValueError):
        await tools.create_scheduled_event("Meetup", start, location="Library")
    created = await tools.create_scheduled_event(
        "Meetup", start, location="Library", end_time=end
    )
    assert created["location"] == "Library"
    assert await tools.list_scheduled_events() == [created]
    await tools.edit_scheduled_event(1, name="New name")
    event.edit.assert_awaited_once_with(name="New name")
    await tools.cancel_scheduled_event(1)
    event.cancel.assert_awaited_once()
