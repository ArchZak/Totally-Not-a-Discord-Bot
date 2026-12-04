import json
import re

import discord
from fastmcp.exceptions import ToolError
from fastmcp.server.middleware import Middleware
from mcp.types import TextContent

from bot import exceptions

# Strip terminal controls and bidirectional display overrides from Discord text.
CONTROLS = re.compile(r"[\x00-\x08\x0b-\x1f\x7f-\x9f\u202a-\u202e\u2066-\u2069]")


def clean(value):
    if isinstance(value, str):
        return CONTROLS.sub("", value)
    if isinstance(value, list):
        return [clean(item) for item in value]
    if isinstance(value, dict):
        return {key: clean(item) for key, item in value.items()}
    return value


class DiscordOutput(Middleware):
    async def on_call_tool(self, context, call_next):
        try:
            result = await call_next(context)
        except Exception as error:
            cause = error.__cause__ or error
            if isinstance(cause, discord.Forbidden):
                raise ToolError(
                    "Discord denied this action. Check bot permissions and role order."
                ) from None
            if isinstance(cause, discord.NotFound):
                raise ToolError("Discord could not find the requested item.") from None
            if isinstance(cause, discord.HTTPException):
                raise ToolError(f"Discord returned HTTP {cause.status}.") from None
            if isinstance(cause, (ValueError, exceptions.DiscordToolError)):
                raise ToolError(clean(str(cause))) from None
            raise
        result.structured_content = clean(result.structured_content)
        for block in result.content:
            if isinstance(block, TextContent):
                try:
                    data = json.loads(block.text)
                except ValueError:
                    block.text = clean(block.text)
                else:
                    block.text = json.dumps(clean(data), ensure_ascii=False)
        return result
