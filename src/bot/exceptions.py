class DiscordToolError(Exception):
    """An actionable error from a Discord tool."""


# region Category Errors


class CategoryNotFoundError(DiscordToolError):
    """Raised when a category with the specified ID is not found."""


# endregion

# region Channel Errors


class ChannelNotFoundError(DiscordToolError):
    """Raised when a channel with the specified ID is not found."""


# endregion

# region Enforcement Errors

# endregion

# region Message Errors


class MessageOwnershipError(DiscordToolError):
    """Raised when trying to mutate a message not owned by the bot."""


class MessageNotFoundError(DiscordToolError):
    """Raised when a message with the specified ID is not found."""


# endregion

# region Role Errors


class RoleNotFoundError(DiscordToolError):
    """Raised when a role with the specified ID is not found."""


# endregion


# region Guild Errors


class GuildNotFoundError(DiscordToolError):
    """Raised when a guild with the specified ID is not found."""


class MemberNotFoundError(DiscordToolError):
    """Raised when a user with the specified ID is not found."""


# endregion
