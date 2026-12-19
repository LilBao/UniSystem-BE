from collections.abc import Awaitable, Callable
from functools import lru_cache
from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.adapters.archive import SafeZipExtractor
from app.adapters.auth_client import AuthClientAdapter
from app.adapters.bm25_retriever import BM25Retriever
from app.adapters.book_reference_adapter import BookReferenceAdapter
from app.adapters.claim_llm import ClaimLLMAdapter
from app.adapters.colab_parser import ColabParserAdapter
from app.adapters.crossref import CrossrefAdapter
from app.adapters.graphify import GraphifyAdapter
from app.adapters.llm_ai_signal_auditor import LLMAISignalAuditor
from app.adapters.llm_citation_judge import LLMCitationJudge
from app.adapters.llm_code_judge import LLMCodeConsistencyJudge
from app.adapters.llm_rubric_evaluator import LLMRubricEvaluator
from app.adapters.local_parser import LocalParserAdapter
from app.adapters.open_access import OpenAccessAdapter
from app.adapters.parser import PaddleParserAdapter
from app.adapters.web_reference_adapter import WebReferenceAdapter
from app.core.config import get_settings
from app.core.database import get_session
from app.core.error_codes import ErrorCode
from app.core.exceptions import AppError
from app.core.security import AuthenticatedUser, GlobalRole, Permission
from app.repositories.artifact_repository import ArtifactRepository, GraphArtifactWriter
from app.repositories.cloudinary_repository import CloudinaryRepository
from app.repositories.code_repository import CodeRepository
from app.repositories.course_repository import CourseRepository
from app.repositories.document_repository import DocumentRepository
from app.repositories.group_repository import GroupRepository
from app.repositories.p1_repository import P1Repository
from app.repositories.p2_repository import P2Repository
from app.repositories.p3_repository import P3Repository
from app.repositories.p4_repository import P4Repository
from app.repositories.pipeline_repository import PipelineRepository
from app.repositories.project_repository import ProjectRepository
from app.repositories.reference_repository import ReferenceRepository
from app.repositories.rubric_repository import RubricRepository
from app.repositories.submission_repository import SubmissionRepository
from app.repositories.user_repository import UserRepository
from app.services.common.course_service import CourseService
from app.services.common.file_upload_service import FileUploadService
from app.services.common.group_service import GroupService
from app.services.common.project_service import ProjectService
from app.services.common.rubric_service import RubricService
from app.services.common.submission_service import SubmissionService
from app.services.common.user_service import UserService
from app.services.layer1.claim_extraction_service import ClaimExtractionService
from app.services.layer1.layer1_service import Layer1Service
from app.services.layer1.reference_extraction_service import ReferenceExtractionService
from app.services.layer1.report_preprocessing_service import ReportPreprocessingService
from app.services.layer1.source_code_preprocessing_service import SourceCodePreprocessingService
from app.services.layer2.pipeline1.geval_scoring_service import GEvalScoringService
from app.services.layer2.pipeline1.pipeline1_service import Pipeline1Service
from app.services.layer2.pipeline1.section_understanding_service import (
    SectionUnderstandingService,
)
from app.services.layer2.pipeline2.citation_verification_service import CitationVerificationService
from app.services.layer2.pipeline2.pipeline2_service import Pipeline2Service
from app.services.layer2.pipeline2.reference_resolution_service import ReferenceResolutionService
from app.services.layer2.pipeline3.cascade_execution_service import CascadeExecutionService
from app.services.layer2.pipeline3.code_highlight_service import CodeHighlightService
from app.services.layer2.pipeline3.code_semantic_judge_service import CodeSemanticJudgeService
from app.services.layer2.pipeline3.pipeline3_service import Pipeline3Service
from app.services.layer2.pipeline3.structural_consistency_service import (
    StructuralConsistencyService,
)
from app.services.layer2.pipeline4.pipeline4_service import Pipeline4Service
from app.services.layer2.pipeline4.stylometry_analyzer import StylometryAnalyzer


@lru_cache
def get_parser_adapter() -> PaddleParserAdapter | LocalParserAdapter | ColabParserAdapter:
    settings = get_settings()
    if settings.ocr_provider == "local":
        return LocalParserAdapter(settings)
    if settings.ocr_provider == "colab":
        return ColabParserAdapter(settings)
    return PaddleParserAdapter(settings)


def get_file_upload_service() -> FileUploadService:
    settings = get_settings()
    return FileUploadService(CloudinaryRepository(settings), settings)


def get_submission_service(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> SubmissionService:
    settings = get_settings()
    return SubmissionService(
        SubmissionRepository(session),
        ArtifactRepository(session, settings),
        settings,
    )


def get_user_service(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> UserService:
    return UserService(UserRepository(session))


def get_course_service(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> CourseService:
    return CourseService(CourseRepository(session))


def get_project_service(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> ProjectService:
    return ProjectService(ProjectRepository(session))


def get_group_service(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> GroupService:
    return GroupService(GroupRepository(session))


def get_rubric_service(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> RubricService:
    return RubricService(RubricRepository(session))


def get_layer1_service(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> Layer1Service:
    settings = get_settings()

    reader = ArtifactRepository(session, settings)
    writer = GraphArtifactWriter(
        CloudinaryRepository(settings),
        settings,
    )

    return Layer1Service(
        submission_repository=SubmissionRepository(session),
        pipeline_repository=PipelineRepository(session),
        document_repository=DocumentRepository(session),
        code_repository=CodeRepository(session),
        reference_repository=ReferenceRepository(session),
        report_preprocessor=ReportPreprocessingService(
            reader,
            get_parser_adapter(),
            settings,
        ),
        claim_extractor=ClaimExtractionService(
            ClaimLLMAdapter(settings),
        ),
        source_code_preprocessor=SourceCodePreprocessingService(
            reader,
            SafeZipExtractor(settings),
            GraphifyAdapter(settings),
            writer,
            settings,
        ),
        reference_extractor=ReferenceExtractionService(),
    )


def get_reference_resolution_service(
    session: Annotated[
        AsyncSession,
        Depends(get_session),
    ],
) -> ReferenceResolutionService:
    settings = get_settings()

    return ReferenceResolutionService(
        ReferenceRepository(session),
        CrossrefAdapter(settings),
        settings,
        OpenAccessAdapter(settings),
        WebReferenceAdapter(settings),
        BookReferenceAdapter(settings),
    )


def get_pipeline2_service(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> Pipeline2Service:
    settings = get_settings()
    return Pipeline2Service(
        SubmissionRepository(session),
        PipelineRepository(session),
        P2Repository(session),
        ReferenceResolutionService(
            ReferenceRepository(session),
            CrossrefAdapter(settings),
            settings,
            OpenAccessAdapter(settings),
            WebReferenceAdapter(settings),
            BookReferenceAdapter(settings),
        ),
        CitationVerificationService(
            LLMCitationJudge(settings),
            settings,
            BM25Retriever(),
        ),
    )


def get_pipeline3_service(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> Pipeline3Service:
    settings = get_settings()
    return Pipeline3Service(
        SubmissionRepository(session),
        PipelineRepository(session),
        P3Repository(session),
        StructuralConsistencyService(),
        CodeSemanticJudgeService(
            confidence_threshold=settings.citation_judge_confidence_threshold,
            llm=LLMCodeConsistencyJudge(settings),
            max_cards=settings.code_judge_max_cards,
        ),
        CascadeExecutionService(),
        CodeHighlightService(),
        semantic_concurrency=settings.code_judge_concurrency,
    )


def get_pipeline4_service(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> Pipeline4Service:
    settings = get_settings()
    return Pipeline4Service(
        submission_repository=SubmissionRepository(session),
        pipeline_repository=PipelineRepository(session),
        p4_repository=P4Repository(session),
        stylometry_analyzer=StylometryAnalyzer(),
        llm_auditor=LLMAISignalAuditor(settings),
        max_llm_segments=5,
        llm_concurrency=2,
    )


def get_p1_repository(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> P1Repository:
    return P1Repository(session)


def get_pipeline1_service(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> Pipeline1Service:
    settings = get_settings()
    evaluator = LLMRubricEvaluator(settings)
    return Pipeline1Service(
        submission_repository=SubmissionRepository(session),
        pipeline_repository=PipelineRepository(session),
        p1_repository=P1Repository(session),
        section_service=SectionUnderstandingService(
            max_evidence_items=settings.rubric_max_evidence_blocks,
            max_input_chars=settings.rubric_judge_max_input_chars,
            max_item_chars=settings.rubric_max_item_chars,
        ),
        scoring_service=GEvalScoringService(
            evaluator=evaluator,
            default_runs=settings.rubric_geval_runs,
            default_variance_threshold=settings.rubric_variance_threshold,
        ),
        evaluator=evaluator,
        settings=settings,
    )



bearer_scheme = HTTPBearer(auto_error=False, scheme_name="BearerAuth")


def get_auth_client() -> AuthClientAdapter:
    return AuthClientAdapter(get_settings())


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    auth_client: Annotated[AuthClientAdapter, Depends(get_auth_client)],
) -> AuthenticatedUser:
    if (
        credentials is None
        or credentials.scheme.lower() != "bearer"
        or not credentials.credentials.strip()
    ):
        raise AppError(ErrorCode.UNAUTHORIZED)
    return await auth_client.verify_token(credentials.credentials.strip())


async def get_optional_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    auth_client: Annotated[AuthClientAdapter, Depends(get_auth_client)],
) -> AuthenticatedUser | None:
    settings = get_settings()
    if credentials is None:
        if settings.auth_enforced:
            raise AppError(ErrorCode.UNAUTHORIZED)
        return None
    if credentials.scheme.lower() != "bearer" or not credentials.credentials.strip():
        raise AppError(ErrorCode.UNAUTHORIZED, "Invalid authorization header")
    return await auth_client.verify_token(credentials.credentials.strip())


def require_global_roles(
    *roles: GlobalRole,
) -> Callable[..., Awaitable[AuthenticatedUser]]:
    async def _dependency(
        current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    ) -> AuthenticatedUser:
        if not current_user.has_any_global_role(*roles):
            allowed_str = ", ".join(r.value for r in roles)
            raise AppError(
                ErrorCode.FORBIDDEN,
                f"Requires global role in [{allowed_str}]",
            )
        return current_user

    return _dependency


def require_permissions(
    *permissions: Permission,
) -> Callable[..., Awaitable[AuthenticatedUser]]:
    async def _dependency(
        current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    ) -> AuthenticatedUser:
        for perm in permissions:
            if not current_user.has_permission(perm):
                raise AppError(
                    ErrorCode.FORBIDDEN,
                    f"Missing required permission: {perm.value}",
                )
        return current_user

    return _dependency
