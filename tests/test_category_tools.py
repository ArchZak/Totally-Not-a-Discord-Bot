from unittest.mock import AsyncMock, MagicMock

import discord
import pytest

from bot.tools import guild_tools


@pytest.mark.asyncio
@pytest.mark.parametrize("include_children", [True, False])
async def test_duplicate_category(monkeypatch, include_children):
    source = MagicMock(spec=discord.CategoryChannel)
    destination = MagicMock(spec=discord.CategoryChannel)
    destination.id = 99
    source.clone = AsyncMock(return_value=destination)
    children = [
        MagicMock(spec=discord.TextChannel),
        MagicMock(spec=discord.VoiceChannel),
    ]
    for index, child in enumerate(children):
        child.permissions_synced = bool(index)
        child.clone = AsyncMock()
        child.clone.return_value.id = index + 1
    source.channels = children
    guild = MagicMock()
    guild.get_channel.return_value = source
    monkeypatch.setattr(guild_tools, "configured_guild", lambda: guild)
    result = await guild_tools.duplicate_category(1, "copy", include_children)
    assert result == dict(
        category_id="99",
        channel_ids=["1", "2"] if include_children else [],
        complete=True,
    )
    for child in children:
        if include_children:
            child.clone.return_value.move.assert_awaited_once_with(
                end=True,
                category=destination,
                sync_permissions=child.permissions_synced,
            )
        else:
            child.clone.assert_not_awaited()
