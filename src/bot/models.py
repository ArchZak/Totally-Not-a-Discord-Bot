from datetime import datetime
from typing import Literal, Optional, Required, TypedDict

from pydantic import BaseModel, Field


class Message(BaseModel):
    content: str
    author_id: int
    channel_id: int
    timestamp: datetime


class Role(BaseModel):
    name: str
    role_id: int
    hoist: bool
    position: int
    mentionable: bool
    color: Optional[int]
    secondary_color: Optional[int] = None
    tertiary_color: Optional[int] = None


class Channel(BaseModel):
    name: str
    channel_id: int
    channel_description: Optional[str] = None
    channel_type: str


class ChannelParam(TypedDict, total=False):
    name: Required[str]
    channel_type: Literal["text", "voice", "forum"]
    is_private: bool
    allowed_role_ids: list[int] | None


class ChannelEditParam(TypedDict, total=False):
    channel_id: Required[int]
    new_name: str
    new_parent_id: int
    is_private: bool
    allowed_role_ids: list[int] | None


class Category(BaseModel):
    name: str
    category_id: int
    is_private: bool
    allowed_role_ids: list[int]
    channels: Optional[list[Channel]] = None


class CategoryParam(TypedDict, total=False):
    name: Required[str]
    is_private: bool
    allowed_role_ids: list[int] | None


class Attachment(BaseModel):
    filename: str = Field(min_length=1, max_length=255, pattern=r"^[^/\\\x00-\x1f]+$")
    content_base64: str = Field(max_length=13_981_016)


class EmbedField(BaseModel):
    name: str = Field(min_length=1, max_length=256)
    value: str = Field(min_length=1, max_length=1024)
    inline: bool = True


class Embed(BaseModel):
    fields: list[EmbedField] = Field(default_factory=list, max_length=25)
    title: Optional[str] = None
    type: str = "rich"
    description: Optional[str] = None
    url: Optional[str] = None
    timestamp: Optional[datetime] = None
    color: Optional[int] = None


class Member(BaseModel):
    user_id: int
    nickname: Optional[str] = None
    roles: list[int]
    date_joined: Optional[datetime] = None


class User(BaseModel):
    user_id: int
    username: str
    discriminator: str
    is_bot: bool
    member_details: Optional[Member] = None
