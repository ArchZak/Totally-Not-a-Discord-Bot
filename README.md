# Totally-Not-a-Discord-Bot-MCP

Totally-Not-a-Discord-Bot (Totally-not-a-Bot) is a local Model Context Protocol (MCP) server for managing a Discord server, with a particular focus on moderation and security. Your MCP client chooses the tools, and your Discord bot carries out the actions.

I started this project because I wanted to become familiar with developing MCPs. I was able to struggle with certain architectural choices, logic, and other decisions that influenced the whole project. I built many mental models about MCPs and agentic AIs, and if I ever have to develop another MCP in the future, it'll go by way faster, and be a much more efficient process.

## Project Map

```text
docs/
|-- tdd/                    Historical MCP and agent design drafts
`-- todo.md                 Release checklist and feature audit
src/bot/
|-- server.py               MCP tool registration and stdio entry point
|-- app.py                  Shared FastMCP instance and Discord client
|-- discord_bot.py          Discord gateway connection
|-- tools/                  Tool signatures and handlers
|-- internals/
|   |-- services/           Discord operations and moderation case storage
|   `-- dto/                Conversion from Discord objects to return models
|-- models.py               Request and response models
|-- exceptions.py           Tool errors
`-- output.py               Result sanitization and error handling
tests/                      Offline tool and stdio integration tests
scripts/tests.py            Standalone Discord bot example
.env.example
pixi.toml
pixi.lock
```

## Prerequisites and Environment Setup

The checked-in Pixi environment targets Apple Silicon macOS and installs Python 3.12. You'll also need a Discord bot account and an MCP client that supports stdio. [Install Pixi](https://pixi.prefix.dev/latest/installation/).

### Local Repository Setup

From the project directory, install the locked dependencies and create your local configuration.

```bash
pixi install --locked
cp .env.example .env
```

## Quick Start and Configuration

### Getting a Discord Bot

1. Create or select an application in the [Discord Developer Portal](https://discord.com/developers/applications).
2. In the **Bot** settings, enable the **Server Members** and **Message Content** intents. Copy the bot token into `DISCORD_BOT_TOKEN` in your local `.env`.
3. Install the bot in the server you want to manage. Grant the permissions for the tools you plan to use. For moderation, place the bot's role above the roles of members it will moderate.
4. Enable Developer Mode in Discord, right-click your server, and choose **Copy Server ID**. Set `DISCORD_BOT_GUILD` to that numeric ID in `.env`.

### Starting the Application

```bash
pixi run mcp
```

This starts the Discord connection and waits for an MCP client on standard input. For everyday use, configure your client to launch this command as described below. Logs go to stderr.

## Architecture

The MCP server and Discord client share an asyncio event loop. A tool call enters through FastMCP, runs a handler in `bot.tools`, and returns the result to the calling client.

```mermaid
graph TD
    A[Discord API] <-->|Discord Bot Connection| B[bot.discord_bot]
    B <-->|Services Layer| C[bot.internals.services]
    C <-->|Tool Execution| D[bot.tools]
    D <-->|Guild Operations| B
    D <-->|FastMCP Server| F[bot.server]
    F <-->|stdio Transport| G[External MCP Client]
    C <-->|Moderation Cases| H[(Case Store)]
```

- **Core bot**. The Discord client connects to the configured server. Services perform Discord operations, and DTOs convert Discord objects into return models.
- **MCP server**. FastMCP registers the tool handlers and publishes their schemas. The output middleware strips display control characters from returned text. Discord content is user-supplied data.
- **Case store**. Moderation tools record the action and notification outcomes separately. The default store uses SQLite.

## MCP Integration Guide

To connect **Totally-not-a-Bot** to your preferred MCP client, register it as a local stdio server.

### Claude Desktop Configuration

On macOS, add this entry to the `mcpServers` object in `~/Library/Application Support/Claude/claude_desktop_config.json`. Replace the paths with the output of `which pixi` and the absolute path to this checkout's `pixi.toml`.

```json
{
  "mcpServers": {
    "discord": {
      "command": "/absolute/path/to/pixi",
      "args": ["run", "--manifest-path", "/absolute/path/to/checkout/pixi.toml", "--locked", "mcp"]
    }
  }
}
```

Reconnect the client and list its tools. Call `get_all_channels_info`, then pass one of the returned IDs to `get_channel_info`. Those two reads verify the connection to your configured Discord server.

## Current Tools

Totally-not-a-Bot exposes 66 tools. The input column lists the parameter names. Your MCP client's tool schema shows which are required and which have defaults.

| Category | Tool Name | Description | Inputs |
| :--- | :--- | :--- | :--- |
| **Messages** | `get_recent_messages` | Fetches recent messages from a channel (default 20), optionally filtered by timestamp | `channel_id`, `limit`, `timestamp` |
|  | `get_pinned_messages` | Fetches all pinned messages in a specific channel | `channel_id` |
|  | `get_thread_from_message` | Reads up to 100 replies from the thread attached to a message | `channel_id`, `message_id` |
|  | `send_message` | Sends text with an optional reply reference and file attachment | `channel_id`, `content`, `reply_to_message_id`, `attachment` |
|  | `edit_message` | Edits a message sent by the bot | `channel_id`, `message_id`, `new_content` |
|  | `delete_message` | Deletes a message sent by the bot | `channel_id`, `message_id` |
|  | `send_embed` | Sends an embed message | `channel_id`, `embed`, `reply_to_message_id` |
|  | `edit_embed` | Edits an embed sent by the bot | `channel_id`, `message_id`, `new_embed` |
|  | `pin_message` | Pins a specific message in a channel | `channel_id`, `message_id`, `reason` |
|  | `unpin_message` | Unpins a specific message in a channel | `channel_id`, `message_id`, `reason` |
|  | `add_reaction` | Adds an emoji reaction to a message | `channel_id`, `message_id`, `emoji` |
|  | `remove_reaction` | Removes the bot's reaction | `channel_id`, `message_id`, `emoji` |
| **Channels** | `get_channel_info` | Fetches metadata for a specific channel | `channel_id` |
|  | `get_all_channels_info` | Lists metadata and details for all channels in the guild | — |
|  | `create_channel` | Creates a text, voice, or forum channel | `name`, `channel_type`, `parent_id`, `is_private`, `allowed_role_ids` |
|  | `edit_channel` | Updates the name, parent category, or visibility settings | `channel_id`, `new_name`, `new_parent_id`, `is_private`, `allowed_role_ids` |
|  | `delete_channel` | Deletes a channel | `channel_id` |
|  | `move_channel` | Moves a channel to a target category | `channel_id`, `new_parent_id` |
|  | `set_channel_position` | Adjusts the position/order of a channel | `channel_id`, `position` |
|  | `bulk_create_channels` | Creates multiple channels in one call | `channels`, `parent_id` |
|  | `bulk_edit_channels` | Updates multiple channels in one call | `channels` |
|  | `bulk_delete_channels` | Deletes multiple channels in one call | `channel_ids` |
| **Categories** | `get_all_categories_info` | Fetches details and channel mappings for all categories | — |
|  | `create_category` | Creates a new category | `name`, `is_private`, `allowed_role_ids` |
|  | `edit_category` | Renames or updates a category | `category_id`, `new_name`, `is_private`, `allowed_role_ids` |
|  | `delete_category` | Deletes a category | `category_id` |
|  | `move_category` | Adjusts category ordering position | `category_id`, `new_position` |
|  | `bulk_create_categories` | Creates multiple categories in one call | `categories` |
|  | `bulk_edit_categories` | Updates multiple categories in one call | `categories` |
|  | `bulk_delete_categories` | Deletes multiple categories in one call | `category_ids` |
|  | `get_category_info` | Fetches one category and its channel list | `category_id` |
|  | `create_category_with_channels` | Creates a category and its child channels | `name`, `channels`, `is_private`, `allowed_role_ids` |
|  | `duplicate_category` | Copies permissions and, by default, child channels in display order | `category_id`, `name`, `include_channels` |
| **Users** | `get_user_info` | Resolves detailed profile, role, and server join details for a user | `user_id` |
|  | `send_direct_message` | Sends a private message to a user | `user_id`, `content` |
|  | `send_direct_message_with_embed` | Sends a private message with a rich embed | `user_id`, `content`, `embed` |
| **Roles** | `get_all_roles` | Lists details of all roles configured in the server | — |
|  | `get_role_by_id` | Retrieves metadata of a specific role | `role_id` |
|  | `assign_role_to_user` | Assigns a role to a server member | `user_id`, `role_id` |
|  | `remove_role_from_user` | Removes a role from a server member | `user_id`, `role_id` |
|  | `create_role` | Creates a new custom role with color/permissions | `name`, `permissions`, `color` |
|  | `edit_role` | Modifies an existing role's configuration | `role_id`, `name`, `permissions`, `color` |
|  | `delete_role` | Deletes a role from the server | `role_id` |
| **Profile** | `set_bot_status` | Sets the bot status to online, idle, dnd, or invisible | `status` |
|  | `set_bot_activity` | Updates the bot's active activity representation (playing, streaming, etc.) | `activity_type`, `activity_name` |
| **Enforcement** | `mute_user` | Applies a server voice mute | `user_id`, `reason` |
|  | `unmute_user` | Clears a server voice mute | `user_id`, `reason` |
|  | `kick_user` | Kicks a user from the server with an optional reason | `user_id`, `reason` |
|  | `ban_user` | Bans a user from the server with an optional reason | `user_id`, `reason` |
|  | `unban_user` | Unbans a user from the server | `user_id`, `reason` |
|  | `move_user` | Moves a user to a specified voice channel | `user_id`, `target_channel_id`, `reason` |
|  | `disconnect_user` | Disconnects a user from voice channels | `user_id`, `reason` |
|  | `timeout_user` | Applies a communication timeout for a specified number of minutes | `user_id`, `duration_minutes`, `reason` |
|  | `clear_timeout` | Clears a communication timeout | `user_id`, `reason` |
|  | `apply_moderation_action` | Applies an action, records a case, and attempts a DM | `user_id`, `action`, `reason`, `duration_minutes`, `target_channel_id` |
|  | `get_member_history` | Lists recent cases for a member recorded through this MCP | `user_id`, `limit` |
|  | `retry_case_notification` | Retries a pending or failed case DM by case ID | `case_id` |
| **Invites** | `list_invites` | Lists active server invites | — |
|  | `create_invite` | Creates a channel invite with time and use limits | `channel_id`, `max_age_seconds`, `max_uses` |
|  | `revoke_invite` | Revokes a server invite by code | `code` |
| **Events** | `list_scheduled_events` | Lists scheduled server events | — |
|  | `create_scheduled_event` | Schedules a voice, stage, or external event | `name`, `start_time`, `channel_id`, `location`, `end_time`, `description` |
|  | `edit_scheduled_event` | Updates the name, times, or description | `event_id`, `name`, `start_time`, `end_time`, `description` |
|  | `cancel_scheduled_event` | Cancels a scheduled event | `event_id` |
| **Server** | `get_server_overview` | Returns the server name, ID, boost tier, and boost count | — |
|  | `list_custom_emojis` | Lists the custom emojis in the server | — |

For `send_message`, supply an attachment as `filename` and `content_base64`. Embed fields take a `name`, `value`, and optional `inline` flag. Scheduled event times include a UTC offset. A partial category copy returns the IDs created so far.

## Moderation cases

Each moderation call records a case, applies the action, saves the outcome, and attempts a DM after successful enforcement. The result includes a case ID, action status, and DM status. If a DM fails, call `retry_case_notification` with the same case ID. Repeated notification calls leave already delivered messages alone. Use `get_member_history` for cases recorded through this MCP in the configured server.

An interrupted request can leave an action pending or a notification marked sending. An ambiguous Discord response can produce an unknown outcome. Check the case and Discord before deciding whether to issue another action. A new moderation call creates a new case.

Cases use SQLite at `~/.local/share/totally-not-a-bot/cases.sqlite3`. Set `TNAB_CASE_DB` to override the path. To use your own tracker, set `TNAB_CASE_STORE_FACTORY` to an importable `module:factory`. The zero-argument factory returns a store implementing [CaseStore](src/bot/internals/services/cases.py). Its status transition must atomically compare the previous value and update it. Keep reads and updates scoped to the supplied guild.

## Development Guide

If you want to contribute features, improve existing APIs, or write your own MCP tools, follow the guidelines below. On top of that, I really encourage anyone to make their own contributions, it'd be super fun to look over and I'd be happy to help.

### Adding a New MCP Tool

All tools are declaration-driven via **FastMCP**, meaning your Python signatures and docstrings directly generate the schemas utilized by the agent:

1. **Implement the Tool**: Open or create the appropriate tool module in `src/bot/tools/` (e.g., `enforcement_tools.py`). Define an asynchronous function, using `typing.Annotated` to describe each parameter:
   ```python
   from typing import Annotated

   async def example_tool(
       user_id: Annotated[int, "The target Discord user ID"],
       reason: Annotated[str | None, "The reason for this action"] = None
   ) -> str:
       """
       Brief description of what the tool does.

       Args:
           user_id (int): The target Discord user ID
           reason (str, optional): The reason for this action
       """
       # Your implementation logic using client services
       return "Success details"
   ```
2. **Register the Tool**: Open [src/bot/server.py](src/bot/server.py), import your function, and add it to the MCP instance:
   ```python
   from bot.tools.enforcement_tools import example_tool

   mcp.add_tool(example_tool)
   ```
3. **Service Layer**: Make sure to write the actual logic inside the service layer, and if you need to, make a dto for returning Pydantic models to the AI.

---

### Pixi Development Tasks

I use Pixi for dependency management and reproducible development tasks.

| Command | Action |
| :--- | :--- |
| `pixi install --locked` | Install the versions recorded in the lockfile. |
| `pixi run mcp` | Start the Discord client and serve MCP tools over stdio. |
| `pixi run test` | Run the offline test suite, including a real stdio client talking to a fixture Discord gateway. |
| `pixi run format` | Sort imports and format the Python code with Ruff. |
| `pixi add <pkg>` | Add a dependency and update the manifest and lockfile. |

## Contributing

Please feel free to contribute to **Totally-not-a-Bot**! This project started as a learning journey for me, and I'm always open to suggestions, features, improvements, and bug fixes.

I'd like to keep PRs small and focused on a single change. If you're adding a tool, update the table above and use the issue or pull request template to describe how you tested it. The [release checklist and feature audit](docs/todo.md) lists ideas for future work.

Before submitting code, run:

```bash
pixi run format
pixi run test
```
