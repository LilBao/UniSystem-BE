from datetime import UTC, datetime
from decimal import Decimal
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest

from app.core.error_codes import ErrorCode
from app.core.exceptions import AppError
from app.models.academic_model import GroupMember, Project, ProjectGroup, RubricVersion, User
from app.models.rubric_model import RubricCriterion
from app.schemas.group_schema import GroupCreate, GroupMemberAdd
from app.schemas.rubric_schema import RubricCriterionInput, RubricVersionCreate
from app.services.common.group_service import MAX_GROUP_MEMBERS, GroupService
from app.services.common.rubric_service import CSE_DEFAULT_RUBRIC_NAME, RubricService


@pytest.mark.asyncio
async def test_group_service_enforces_max_3_students() -> None:
    project_id = uuid4()
    course_id = uuid4()
    group_id = uuid4()
    now = datetime.now(UTC)

    mock_repo = AsyncMock()
    mock_repo.get_project.return_value = Project(
        id=project_id,
        course_id=course_id,
        title="Test Project",
        status="open",
        created_by=uuid4(),
        created_at=now,
        updated_at=now,
    )
    mock_repo.get_by_name.return_value = None

    service = GroupService(mock_repo)

    # 1. Creating group with 4 members fails
    with pytest.raises(AppError) as exc_create:
        await service.create_group(
            project_id,
            GroupCreate(
                name="Nhóm 4 SV",
                leader_user_id=uuid4(),
                member_user_ids=[uuid4(), uuid4(), uuid4()],
            ),
        )
    assert exc_create.value.code == ErrorCode.BAD_REQUEST

    # 2. Adding a 4th member to an existing 3-member group fails
    mock_repo.get.return_value = ProjectGroup(
        id=group_id,
        project_id=project_id,
        name="Nhóm Đủ 3",
        status="active",
        created_at=now,
        updated_at=now,
    )
    mock_repo.get_member.return_value = None
    mock_repo.list_members.return_value = [
        (
            GroupMember(group_id=group_id, project_id=project_id, user_id=uuid4(), role="member"),
            User(id=uuid4(), email=f"s{i}@test.edu", display_name=f"S{i}", global_role="student"),
        )
        for i in range(MAX_GROUP_MEMBERS)
    ]

    with pytest.raises(AppError) as exc_add:
        await service.add_member(
            group_id,
            GroupMemberAdd(user_id=uuid4(), role="member"),
        )
    assert exc_add.value.code == ErrorCode.CONFLICT


@pytest.mark.asyncio
async def test_rubric_service_auto_cse_and_custom_create_activate() -> None:
    project_id = uuid4()
    course_id = uuid4()
    instructor_id = uuid4()
    now = datetime.now(UTC)

    mock_repo = AsyncMock()
    mock_repo.get_project.return_value = Project(
        id=project_id,
        course_id=course_id,
        title="Project GV5",
        status="open",
        created_by=instructor_id,
        created_at=now,
        updated_at=now,
    )
    mock_repo.get_user.return_value = User(
        id=instructor_id,
        email="gv5@hcmut.edu.vn",
        display_name="TS. Võ Quốc Bảo",
        global_role="instructor",
    )
    mock_repo.get_user_names.return_value = {instructor_id: "TS. Võ Quốc Bảo"}
    mock_repo.list_versions.return_value = []
    mock_repo.get_active_version.return_value = None
    mock_repo.get_next_version_no.return_value = 1

    cse_version = RubricVersion(
        id=uuid4(),
        project_id=project_id,
        version_no=1,
        status="published",
        policy_version="1.0-cse",
        config={"name": CSE_DEFAULT_RUBRIC_NAME, "is_cse_default": True},
        published_at=now,
        created_by=instructor_id,
        created_at=now,
    )
    cse_crit = RubricCriterion(
        id=uuid4(),
        rubric_version_id=cse_version.id,
        code="CRIT-1",
        title="Mục tiêu",
        description="Mô tả",
        weight=Decimal("1.0"),
        min_score=Decimal("0"),
        max_score=Decimal("10"),
        ordinal=1,
        grading_rules={},
    )
    mock_repo.create_version_with_criteria.return_value = (cse_version, [cse_crit])

    service = RubricService(mock_repo)

    # 1. Active rubric auto-creates Rubric CSE when project has no rubric
    active = await service.get_active_rubric(project_id)
    assert active.is_cse_default is True
    assert active.name == CSE_DEFAULT_RUBRIC_NAME
    assert active.version_no == 1
    assert active.status == "published"

    # 2. Invalid weight total (!= 100%) is rejected
    with pytest.raises(AppError) as exc_weight:
        await service.create_rubric_version(
            project_id,
            RubricVersionCreate(
                name="Rubric Sai Trọng Số",
                criteria=[
                    RubricCriterionInput(
                        code="C1",
                        title="Tiêu chí 1",
                        weight=Decimal("0.4"),
                        ordinal=1,
                    )
                ],
            ),
        )
    assert exc_weight.value.code == ErrorCode.BAD_REQUEST

    # 3. Valid custom rubric succeeds
    custom_version = RubricVersion(
        id=uuid4(),
        project_id=project_id,
        version_no=2,
        status="published",
        policy_version="2.0",
        config={"name": "Rubric Riêng GV5", "is_cse_default": False},
        published_at=now,
        created_by=instructor_id,
        created_at=now,
    )
    mock_repo.get_next_version_no.return_value = 2
    mock_repo.create_version_with_criteria.return_value = (custom_version, [cse_crit])
    created = await service.create_rubric_version(
        project_id,
        RubricVersionCreate(
            name="Rubric Riêng GV5",
            activate=True,
            criteria=[
                RubricCriterionInput(
                    code="C1",
                    title="Tiêu chí 1",
                    weight=Decimal("1.0"),
                    ordinal=1,
                )
            ],
        ),
    )
    assert created.version_no == 2
    assert created.is_cse_default is False
    assert created.name == "Rubric Riêng GV5"
    mock_repo.retire_published_versions.assert_awaited()

    # Verify default 4-tier grading_rules are auto-populated when omitted
    create_call_kwargs = mock_repo.create_version_with_criteria.await_args.kwargs
    saved_rules = create_call_kwargs["criteria_values"][0]["grading_rules"]
    assert set(saved_rules.keys()) >= {"excellent", "good", "average", "poor"}
    assert all(isinstance(saved_rules[k], str) and saved_rules[k] for k in saved_rules)

    # Verify custom grading_rules provided by instructor are preserved verbatim
    custom_rules_input = {
        "excellent": "9.0 - 10.0: Rất xuất sắc",
        "good": "7.5 - 8.9: Khá tốt",
        "average": "5.0 - 7.4: Đạt cơ bản",
        "poor": "0.0 - 4.9: Chưa đạt",
    }
    await service.create_rubric_version(
        project_id,
        RubricVersionCreate(
            name="Rubric Có Rules Riêng",
            activate=False,
            criteria=[
                RubricCriterionInput(
                    code="C1",
                    title="Tiêu chí 1",
                    weight=Decimal("1.0"),
                    ordinal=1,
                    grading_rules=custom_rules_input,
                )
            ],
        ),
    )
    custom_call_kwargs = mock_repo.create_version_with_criteria.await_args.kwargs
    assert custom_call_kwargs["criteria_values"][0]["grading_rules"] == custom_rules_input

    # 4. Cannot delete CSE default rubric
    mock_repo.get_version.return_value = cse_version
    with pytest.raises(AppError) as exc_del_cse:
        await service.delete_rubric_version(cse_version.id)
    assert exc_del_cse.value.code == ErrorCode.INVALID_STATE_TRANSITION

    # 5. Cannot delete version used by submissions
    mock_repo.get_version.return_value = custom_version
    mock_repo.has_submissions.return_value = True
    mock_repo.has_final_evaluations.return_value = False
    with pytest.raises(AppError) as exc_del_used:
        await service.delete_rubric_version(custom_version.id)
    assert exc_del_used.value.code == ErrorCode.INVALID_STATE_TRANSITION

    # 6. Deleting active custom version without submissions deletes it & restores CSE default
    mock_repo.has_submissions.return_value = False
    mock_repo.list_versions.return_value = [cse_version]
    mock_repo.activate_version.return_value = cse_version
    mock_repo.list_criteria.return_value = [cse_crit]
    await service.delete_rubric_version(custom_version.id)
    mock_repo.delete_version.assert_awaited_once_with(custom_version)
