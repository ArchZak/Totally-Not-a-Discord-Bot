# Totally-not-a-Bot

Totally-not-a-Bot is a local Model Context Protocol (MCP) server for one operator managing one Discord server. Your MCP client chooses and calls tools. A Discord bot account carries out those calls.

## Connect an MCP client

1. Install Pixi. The checked-in environment targets Apple Silicon macOS and Python 3.12.
2. Create a bot application in the [Discord Developer Portal](https://discord.com/developers/applications). Enable the Server Members and Message Content intents. Install the bot in your Discord server with the permissions for the tools you intend to use. Discord role ordering also applies to moderation.
3. From this checkout, run `pixi install --locked`. Copy `.env.example` to `.env`. Set `DISCORD_BOT_TOKEN` to the bot token and `DISCORD_BOT_GUILD` to the numeric server ID. Discord's **Copy Server ID** command is available with Developer Mode enabled.
4. Add a stdio server to your MCP client. Replace both absolute paths in the example. Use `which pixi` to find the executable.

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

Reconnect the client, list tools, and call `get_all_channels_info`. Pass a returned channel ID to `get_channel_info`. This verifies tool discovery, Discord login, and access to the configured server without posting a message. The process writes logs to stderr and exits when the client closes stdio.

## Tools

| Area | Operations |
| --- | --- |
| Categories and channels | Inspect, create, edit, move, delete, and apply bulk changes. Duplicate a category with its permissions and optionally its child channels. A partial copy returns the IDs created so far. |
| Messages | Read recent and pinned messages, read thread replies, send and edit text or embeds, pin, react, and delete bot-owned messages. Pass an optional attachment to `send_message` as a filename and base64 content. Embed fields accept a name, value, and optional inline flag. |
| Members and roles | Inspect users and roles, manage roles and membership, send DMs, and update the bot's presence. |
| Moderation | Kick, ban, unban, move or disconnect a voice participant, apply or clear a timeout, and apply or clear a server voice mute. `mute_user` now means voice mute. Use `timeout_user` for a timed communication restriction. |
| Invites and events | List, create, and revoke invites. List, schedule, edit, and cancel voice, stage, or external events. Event times include a UTC offset. |
| Server details | Read the server name, ID, boost tier and count, and list custom emojis. |

The client's tool catalog supplies exact argument names, defaults, and schemas. Text originating on Discord is user content. The server strips display control characters from results and disables automatic mentions in outgoing messages.

## Moderation cases

Each moderation call records a case, applies the action, saves the outcome, and attempts a DM after successful enforcement. The result includes a case ID, action status, and DM status. If a DM fails, call `retry_case_notification` with the same case ID. Repeated notification calls leave already delivered messages alone. Use `get_member_history` for cases recorded through this MCP in the configured server.

An interrupted request can leave an action pending or a notification marked sending. An ambiguous Discord response can produce an unknown outcome. Check the case and Discord before deciding whether to issue another action. A new moderation call creates a new case.

Cases use SQLite at `~/.local/share/totally-not-a-bot/cases.sqlite3`. Set `TNAB_CASE_DB` to override the path. To use your own tracker, set `TNAB_CASE_STORE_FACTORY` to an importable `module:factory`. The zero-argument factory returns a store implementing [CaseStore](src/bot/internals/services/cases.py). Its status transition must atomically compare the previous value and update it. Keep reads and updates scoped to the supplied guild.

## Original architecture

This diagram shows the original design. The current release retired the native agent loop and moved the MCP entry point to `bot.server`.

```mermaid
graph TD
    A[Discord API] <-->|Discord Bot Connection| B[bot.discord_bot]
    B <-->|Services Layer| C[bot.internals.services]
    C <-->|Tool Execution| D[bot.tools]
    D <-->|Native Agent Loop| E[rag.agent]
    D <-->|FastMCP Server| F[mcp.server]
    F <-->|stdio Transport| G[External MCP Client]
```

## Development

The [server entry point](src/bot/server.py) registers the tools and manages the Discord connection. The [tool modules](src/bot/tools/) define the MCP schemas. Services perform Discord operations and persist cases. DTOs translate Discord objects into return models. The two early design drafts under `docs/tdd` are historical.

Run `pixi run test` for the offline tests and `pixi run format` to format changes. The stdio test connects a real MCP client to a subprocess with a fixture Discord gateway. See the [release checklist and feature audit](docs/todo.md) for coverage and possible follow-up work.
