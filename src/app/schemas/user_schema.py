from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

GlobalRoleLiteral = Literal["user", "student", "instructor", "admin"]


class UserCreate(BaseModel):
    id: UUID | None = None
    email: str = Field(min_length=3, max_length=320)
    display_name: str = Field(min_length=1, max_length=200)
    global_role: GlobalRoleLiteral = "user"
    is_active: bool = True


class UserUpdate(BaseModel):
    display_name: str | None = Field(default=None, min_length=1, max_length=200)
    global_role: GlobalRoleLiteral | None = None
    is_active: bool | None = None


class UserResponse(BaseModel):
    id: UUID
    email: str
    display_name: str
    global_role: str
    is_active: bool
    created_at: datetime
    updated_at: datetime


class UserListResponse(BaseModel):
    items: list[UserResponse]
    total: int
    limit: int
    offset: int


class CourseMembershipSummaryResponse(BaseModel):
    course_id: UUID
    course_code: str
    course_name: str
    term: str
    role: str
    project_id: UUID | None = None
    project_title: str | None = None


class GroupMembershipSummaryResponse(BaseModel):
    group_id: UUID
    project_id: UUID
    group_name: str
    role: str


class UserMembershipsResponse(BaseModel):
    user: UserResponse
    course_memberships: list[CourseMembershipSummaryResponse]
    group_memberships: list[GroupMembershipSummaryResponse]
