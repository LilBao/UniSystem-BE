from typing import Any
from uuid import UUID

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.academic_model import User


class UserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get(self, user_id: UUID) -> User | None:
        return await self.session.get(User, user_id)

    async def get_by_email(self, email: str) -> User | None:
        statement = select(User).where(func.lower(User.email) == email.strip().lower())
        return (await self.session.scalars(statement)).one_or_none()

    async def list(
        self,
        *,
        query: str | None = None,
        global_role: str | None = None,
        is_active: bool | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[User], int]:
        filters: list[Any] = []
        if query and query.strip():
            pattern = f"%{query.strip()}%"
            filters.append(
                or_(
                    User.email.ilike(pattern),
                    User.display_name.ilike(pattern),
                )
            )
        if global_role is not None:
            filters.append(User.global_role == global_role)
        if is_active is not None:
            filters.append(User.is_active == is_active)

        count_stmt = select(func.count()).select_from(User)
        list_stmt = select(User).order_by(User.created_at.desc()).limit(limit).offset(offset)
        for cond in filters:
            count_stmt = count_stmt.where(cond)
            list_stmt = list_stmt.where(cond)

        total = int((await self.session.scalar(count_stmt)) or 0)
        items = list((await self.session.scalars(list_stmt)).all())
        return items, total

    async def create(self, values: dict[str, Any]) -> User:
        user = User(**values)
        self.session.add(user)
        await self.session.flush()
        await self.session.refresh(user)
        return user

    async def update(self, user: User, values: dict[str, Any]) -> User:
        for key, value in values.items():
            setattr(user, key, value)
        await self.session.flush()
        await self.session.refresh(user)
        return user
