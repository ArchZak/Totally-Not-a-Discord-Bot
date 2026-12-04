import asyncio
import os
import sys

from loguru import logger

from bot.app import _client, mcp
from bot.tools import guild_tools
from bot.tools.category_tools import (
    bulk_create_categories,
    bulk_delete_categories,
    bulk_edit_categories,
    create_category,
    create_category_with_channels,
    delete_category,
    edit_category,
    get_all_categories_info,
    get_category_info,
    move_category,
)
from bot.tools.channels_tools import (
    bulk_create_channels,
    bulk_delete_channels,
    bulk_edit_channels,
    create_channel,
    delete_channel,
    edit_channel,
    get_all_channels_info,
    get_channel_info,
    move_channel,
    set_channel_position,
)
from bot.tools.enforcement_tools import (
    apply_moderation_action,
    ban_user,
    clear_timeout,
    disconnect_user,
    get_member_history,
    kick_user,
    move_user,
    mute_user,
    retry_case_notification,
    timeout_user,
    unban_user,
    unmute_user,
)
from bot.tools.messages_tools import (
    add_reaction,
    delete_message,
    edit_embed,
    edit_message,
    get_pinned_messages,
    get_recent_messages,
    get_thread_from_message,
    pin_message,
    remove_reaction,
    send_embed,
    send_message,
    unpin_message,
)
from bot.tools.profile_tools import set_bot_activity, set_bot_status
from bot.tools.role_tools import (
    assign_role_to_user,
    create_role,
    delete_role,
    edit_role,
    get_all_roles,
    get_role_by_id,
    remove_role_from_user,
)
from bot.tools.user_tools import (
    get_user_info,
    send_direct_message,
    send_direct_message_with_embed,
)

mcp.add_tool(guild_tools.get_server_overview)
mcp.add_tool(guild_tools.list_custom_emojis)
mcp.add_tool(guild_tools.list_invites)
mcp.add_tool(guild_tools.create_invite)
mcp.add_tool(guild_tools.revoke_invite)
mcp.add_tool(guild_tools.list_scheduled_events)
mcp.add_tool(guild_tools.create_scheduled_event)
mcp.add_tool(guild_tools.edit_scheduled_event)
mcp.add_tool(guild_tools.cancel_scheduled_event)
mcp.add_tool(guild_tools.duplicate_category)

# Category tools

mcp.add_tool(get_all_categories_info)
mcp.add_tool(bulk_create_categories)
mcp.add_tool(bulk_edit_categories)
mcp.add_tool(bulk_delete_categories)
mcp.add_tool(get_category_info)
mcp.add_tool(create_category_with_channels)
mcp.add_tool(create_category)
mcp.add_tool(edit_category)
mcp.add_tool(delete_category)
mcp.add_tool(move_category)

# Channel tools

mcp.add_tool(get_channel_info)
mcp.add_tool(get_all_channels_info)
mcp.add_tool(bulk_create_channels)
mcp.add_tool(bulk_edit_channels)
mcp.add_tool(bulk_delete_channels)
mcp.add_tool(create_channel)
mcp.add_tool(edit_channel)
mcp.add_tool(delete_channel)
mcp.add_tool(move_channel)
mcp.add_tool(set_channel_position)

# Message tools

mcp.add_tool(get_recent_messages)
mcp.add_tool(get_pinned_messages)
mcp.add_tool(get_thread_from_message)
mcp.add_tool(send_message)
mcp.add_tool(edit_message)
mcp.add_tool(delete_message)
mcp.add_tool(send_embed)
mcp.add_tool(edit_embed)
mcp.add_tool(pin_message)
mcp.add_tool(unpin_message)
mcp.add_tool(add_reaction)
mcp.add_tool(remove_reaction)

# Profile tools

mcp.add_tool(set_bot_status)
mcp.add_tool(set_bot_activity)

# Role tools

mcp.add_tool(get_all_roles)
mcp.add_tool(get_role_by_id)
mcp.add_tool(assign_role_to_user)
mcp.add_tool(remove_role_from_user)
mcp.add_tool(create_role)
mcp.add_tool(edit_role)
mcp.add_tool(delete_role)

# User tools

mcp.add_tool(get_user_info)
mcp.add_tool(send_direct_message)
mcp.add_tool(send_direct_message_with_embed)

# Enforcement tools

mcp.add_tool(apply_moderation_action)
mcp.add_tool(clear_timeout)
mcp.add_tool(get_member_history)
mcp.add_tool(retry_case_notification)
mcp.add_tool(timeout_user)
mcp.add_tool(mute_user)
mcp.add_tool(unmute_user)
mcp.add_tool(kick_user)
mcp.add_tool(ban_user)
mcp.add_tool(unban_user)
mcp.add_tool(move_user)
mcp.add_tool(disconnect_user)

# Redirect loguru to stderr to avoid breaking MCP stdio transport
logger.remove()
logger.add(sys.stderr, level="INFO")


async def main():
    token = os.getenv("DISCORD_BOT_TOKEN")
    if not token or not _client.discord_bot_guild:
        raise SystemExit("Set DISCORD_BOT_TOKEN and DISCORD_BOT_GUILD before launch.")
    async with _client:
        gateway = asyncio.create_task(_client.start(token))
        ready = asyncio.create_task(_client.wait_until_ready())
        tasks = [gateway, ready]
        try:
            await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
            if gateway.done():
                await gateway
                raise RuntimeError("Discord disconnected during startup")
            await ready
            if _client.get_guild(_client.discord_bot_guild) is None:
                raise SystemExit("The bot cannot access the configured Discord server.")
            server = asyncio.create_task(mcp.run_async(transport="stdio"))
            tasks.append(server)
            done, _ = await asyncio.wait(
                [gateway, server], return_when=asyncio.FIRST_COMPLETED
            )
            for task in done:
                await task
        finally:
            for task in tasks:
                task.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)


if __name__ == "__main__":
    asyncio.run(main())
