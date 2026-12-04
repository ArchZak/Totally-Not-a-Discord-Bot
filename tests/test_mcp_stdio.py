import sys
from pathlib import Path

import pytest
from fastmcp import Client
from fastmcp.client.transports import StdioTransport

ROOT = Path(__file__).resolve().parents[1]

# Exercise the real server entry point and wire transport with a local Discord gateway.
GATEWAY = """
import asyncio
from types import SimpleNamespace
from unittest.mock import MagicMock
import discord
from bot import server

client = server._client
channel = MagicMock(spec=discord.TextChannel)
channel.id, channel.name, channel.guild.id = 42, "general", 1
channel.topic, channel.type = "hello" + chr(27), discord.ChannelType.text
async def start(token):
    client._ready.set()
    await asyncio.Event().wait()
client.start = start
client.get_guild = lambda guild_id: SimpleNamespace(id=1)
client.get_channel = lambda channel_id: channel if channel_id == 42 else None
asyncio.run(server.main())
"""


@pytest.mark.asyncio
async def test_launch_discover_and_read_channel():
    transport = StdioTransport(
        sys.executable,
        ["-c", GATEWAY],
        cwd=str(ROOT),
        env={
            "PYTHONPATH": str(ROOT / "src"),
            "DISCORD_BOT_GUILD": "1",
            "DISCORD_BOT_TOKEN": "fixture",
        },
    )
    async with Client(transport) as client:
        tools = {tool.name for tool in await client.list_tools()}
        assert {
            "duplicate_category",
            "send_message",
            "apply_moderation_action",
            "get_channel_info",
        } <= tools
        result = await client.call_tool("get_channel_info", {"channel_id": 42})
        assert result.data.name == "general"
        assert result.data.channel_description == "hello"
        failure = await client.call_tool(
            "get_channel_info", {"channel_id": 23}, raise_on_error=False
        )
        assert failure.is_error
