# MCP release checklist

The release targets one operator, one Discord server, and a local stdio MCP client.

- [x] Retire the autonomous AI loop, its runtime dependencies, and its launch mode.
- [x] Record moderation cases locally and expose member history, including an integration point for other infraction trackers.
- [x] Combine enforcement, case recording, and member notification. Retry failed DMs by case ID. Separate voice mute, timeout, and their reversals.
- [x] Duplicate categories with permissions and optional child channels. Expose category creation with multiple channels as a combined action.
- [x] List, create, and revoke invites with expiration and use limits.
- [x] List, create, edit, and cancel scheduled events.
- [x] Expose server boost information and custom emojis.
- [x] Add file attachments and embed fields.
- [x] Review service coverage, tool outputs, and error handling. Test stdio discovery and channel reads against a fixture gateway.
- [x] Document architecture and client setup. Add issue and pull request templates.
- [x] Verify client launch, discovery, and a channel read over stdio with the operator-selected offline fixture.

## Service coverage audit

The release implements the named gaps. The additional capabilities below are candidates for a future scope decision. The comparison uses the [discord.py API reference](https://discordpy.readthedocs.io/en/stable/api.html) and the SDK version in the project lockfile.

| Tool group | Available in this release | Additional capabilities to consider |
| --- | --- | --- |
| Categories and channels | Individual and bulk administration, permission settings, category copies | Expanded channel settings such as slow mode and forum tags |
| Messages | History, pins, reactions, attachments, embed fields, thread reads | Thread creation and archival, polls, multiple attachments |
| Members and roles | User details, DMs, role assignment and edits | Nickname edits and role reordering |
| Moderation | Member case history, enforcement, separate DM receipts | Importing actions performed manually in Discord |
| Profile | Presence and activity | Bot avatar changes |
| Server | Boost overview, emoji listing, invite lifecycle, scheduled event lifecycle | Emoji management and event attendance |
