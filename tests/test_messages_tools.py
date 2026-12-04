from unittest.mock import AsyncMock, MagicMock

import discord
import pytest

from bot.internals.services import messages_services as messages
from bot.models import Attachment, Embed


@pytest.mark.asyncio
async def test_attachment_and_embed_fields(monkeypatch):
    channel = MagicMock(spec=discord.TextChannel)
    guild = MagicMock(filesize_limit=1024)
    guild.get_channel_or_thread.return_value = channel
    channel.guild.id = messages._client.discord_bot_guild
    monkeypatch.setattr(messages._client, "get_guild", lambda _: guild)
    monkeypatch.setattr(messages._client, "get_channel", lambda _: channel)

    async def inspect_upload(content, file):
        assert file.filename == "sample.txt"
        assert file.fp.read() == b"hello"

    channel.send = AsyncMock(side_effect=inspect_upload)
    await messages.send_message_service(
        1,
        "sample",
        attachment=Attachment(filename="sample.txt", content_base64="aGVsbG8="),
    )
    channel.send = AsyncMock()
    await messages.send_embed_service(
        1, Embed(fields=[dict(name="Release", value="Ready")])
    )
    assert channel.send.await_args.kwargs["embed"].fields[0].value == "Ready"
