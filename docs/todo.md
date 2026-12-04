# TNAB TODO List

## Release scope

Deliver a local stdio MCP server for one operator managing one Discord server. A fresh MCP client should be able to launch the server, discover its tools, and fetch a channel using the documented setup.

Finish the named items in all three priority tiers. During the Discord feature audit, implement the named gaps and record additional gaps by tool group for a scope decision.

## Priority items

- [ ] Retire the experimental autonomous AI loop, its launch mode, and its loop-only dependencies. Keep the Discord client that executes MCP tool calls. Focus development on the MCP server.
- [ ] Expose member history through an MCP tool. Identify its coverage as moderation cases recorded through this MCP.
- [] more bulk / combining actions
    - [ ] Apply the action, record the case, and attempt a DM. Return the case ID and separate action and DM outcomes. Support retrying a failed notification by case ID without repeating enforcement.

## Slightly less priority items

- [] enforcement
    - [ ] Expose timeout and voice mute separately, each with its own reversal.
    - [ ] Store cases locally by default and allow developers to connect an existing infraction tracker.
- [] issue and pr template

## Eventual items

- [] duplicate category and its channels
- [] schedule server events
- [] invite link handling
- [] fetching other server specific details like nitro, emojis, etc
- [] Go through docs and do thorough checks of what each type of service is missing, such as attaching files to messages, or adding fields to embeds
- [] sanitize outputs for security purposes
- [] final checks on error handling and failing gracefully
- [] Overview of the project + other architecture
