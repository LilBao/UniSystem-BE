from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

CourseStatusLiteral = Literal["draft", "active", "archived"]
CourseRoleLiteral = Literal["instructor", "ta", "student", "reviewer"]


class CourseCreate(BaseModel):
    code: str = Field(min_length=1, max_length=64)
    name: str = Field(min_length=1, max_length=255)
    term: str = Field(min_length=1, max_length=64)
    status: CourseStatusLiteral = "active"
    created_by: UUID | None = None


class CourseUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    term: str | None = Field(default=None, min_length=1, max_length=64)
    status: CourseStatusLiteral | None = None


class CourseResponse(BaseModel):
    id: UUID
    code: str
    name: str
    term: str
    status: str
    created_by: UUID
    created_at: datetime
    updated_at: datetime


class CourseListResponse(BaseModel):
    items: list[CourseResponse]
    total: int
    limit: int
    offset: int


class CourseMemberAdd(BaseModel):
    user_id: UUID
    role: CourseRoleLiteral = "student"


class CourseMemberBatchAdd(BaseModel):
    members: list[CourseMemberAdd] = Field(min_length=1, max_length=500)


class CourseMemberUpdate(BaseModel):
    role: CourseRoleLiteral


class CourseMemberResponse(BaseModel):
    course_id: UUID
    user_id: UUID
    role: str
    email: str
    display_name: str
    created_at: datetime


class CourseMemberListResponse(BaseModel):
    items: list[CourseMemberResponse]
    total: int
