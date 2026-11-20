from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

GlobalRoleLiteral = Literal["user", "admin"]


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
