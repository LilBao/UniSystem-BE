import logging
from collections.abc import AsyncIterator

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import get_settings

logger = logging.getLogger("uvicorn.error")

engine = create_async_engine(get_settings().database_url, pool_pre_ping=True)
SessionFactory = async_sessionmaker(engine, expire_on_commit=False)

_IDEMPOTENT_MIGRATION_STATEMENTS: tuple[str, ...] = (
    """
    CREATE UNIQUE INDEX IF NOT EXISTS uq_reference_documents_normalized_doi
    ON reference_documents (lower(doi))
    WHERE doi IS NOT NULL
    """,
    """
    CREATE UNIQUE INDEX IF NOT EXISTS uq_reference_documents_canonical_url
    ON reference_documents (canonical_url)
    WHERE canonical_url IS NOT NULL
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_submission_references_resolution
    ON submission_references (submission_id, resolver_status)
    """,
)

_LOCAL_SEED_STATEMENTS: tuple[str, ...] = (
    """
    INSERT INTO users (id, email, display_name)
    VALUES (
        '00000000-0000-4000-8000-000000000001',
        'local-test@example.test',
        'Local Test'
    )
    ON CONFLICT DO NOTHING
    """,
    """
    INSERT INTO courses (id, code, name, term, created_by)
    VALUES (
        '00000000-0000-4000-8000-000000000002',
        'DACN-LOCAL',
        'Local course',
        'HK261',
        '00000000-0000-4000-8000-000000000001'
    )
    ON CONFLICT DO NOTHING
    """,
    """
    INSERT INTO course_memberships (course_id, user_id, role)
    VALUES (
        '00000000-0000-4000-8000-000000000002',
        '00000000-0000-4000-8000-000000000001',
        'student'
    )
    ON CONFLICT DO NOTHING
    """,
    """
    INSERT INTO projects (id, course_id, title, status, created_by)
    VALUES (
        '00000000-0000-4000-8000-000000000003',
        '00000000-0000-4000-8000-000000000002',
        'Local project',
        'open',
        '00000000-0000-4000-8000-000000000001'
    )
    ON CONFLICT (id) DO UPDATE
    SET status = 'open'
    """,
    """
    INSERT INTO project_groups (id, project_id, name)
    VALUES (
        '00000000-0000-4000-8000-000000000004',
        '00000000-0000-4000-8000-000000000003',
        'Local group'
    )
    ON CONFLICT DO NOTHING
    """,
    """
    INSERT INTO group_members (group_id, project_id, user_id)
    VALUES (
        '00000000-0000-4000-8000-000000000004',
        '00000000-0000-4000-8000-000000000003',
        '00000000-0000-4000-8000-000000000001'
    )
    ON CONFLICT DO NOTHING
    """,
    """
    INSERT INTO rubric_versions (
        id, project_id, version_no, status, policy_version, published_at, created_by
    )
    VALUES (
        '00000000-0000-4000-8000-000000000005',
        '00000000-0000-4000-8000-000000000003',
        1,
        'published',
        '1.0',
        NOW(),
        '00000000-0000-4000-8000-000000000011'
    )
    ON CONFLICT (id) DO NOTHING
    """,
)


async def ensure_schema_migrations() -> None:
    """Apply idempotent incremental migrations and local seed data if base schema exists."""
    try:
        settings = get_settings()
        async with engine.begin() as conn:
            users_table = await conn.scalar(text("SELECT to_regclass('public.users')"))
            if users_table is None:
                logger.warning(
                    "Database table 'public.users' does not exist yet; "
                    "run db/migrations/001_initial_schema.sql first."
                )
                return

            for statement in _IDEMPOTENT_MIGRATION_STATEMENTS:
                await conn.execute(text(statement))

            if settings.app_env == "local":
                for statement in _LOCAL_SEED_STATEMENTS:
                    await conn.execute(text(statement))
        logger.info(
            "Database incremental migrations and local seed data verified "
            "(002_ref_resolution, seed_local)."
        )
    except Exception as exc:
        logger.warning("Could not auto-apply incremental database migrations on startup: %s", exc)


async def get_session() -> AsyncIterator[AsyncSession]:
    async with SessionFactory() as session:
        async with session.begin():
            yield session
