from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

GroupStatusLiteral = Literal["active", "locked", "archived"]
GroupRoleLiteral = Literal["leader", "member"]


class GroupCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    leader_user_id: UUID | None = None
    member_user_ids: list[UUID] = Field(default_factory=list)


class GroupUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    status: GroupStatusLiteral | None = None


class GroupMemberAdd(BaseModel):
    user_id: UUID
    role: GroupRoleLiteral = "member"


class GroupMemberUpdate(BaseModel):
    role: GroupRoleLiteral


class GroupMemberResponse(BaseModel):
    group_id: UUID
    project_id: UUID
    user_id: UUID
    role: str
    email: str
    display_name: str
    joined_at: datetime


class GroupResponse(BaseModel):
    id: UUID
    project_id: UUID
    name: str
    status: str
    created_at: datetime
    updated_at: datetime
    members: list[GroupMemberResponse] = Field(default_factory=list)


class GroupListResponse(BaseModel):
    items: list[GroupResponse]
    total: int
