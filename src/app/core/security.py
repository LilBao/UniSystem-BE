import base64
import binascii
import hashlib
import hmac
import json
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from enum import StrEnum
from typing import Any, Final
from uuid import UUID

from app.core.config import Settings
from app.core.error_codes import ErrorCode
from app.core.exceptions import AppError

_HASH_ALGORITHMS: Final[dict[str, Callable[[], Any]]] = {
    "HS256": hashlib.sha256,
    "HS384": hashlib.sha384,
    "HS512": hashlib.sha512,
}


class GlobalRole(StrEnum):
    USER = "user"
    STUDENT = "student"
    INSTRUCTOR = "instructor"
    ADMIN = "admin"


class CourseRole(StrEnum):
    INSTRUCTOR = "instructor"
    TA = "ta"
    STUDENT = "student"
    REVIEWER = "reviewer"


class GroupRole(StrEnum):
    LEADER = "leader"
    MEMBER = "member"


class TokenType(StrEnum):
    ACCESS = "access"
    REFRESH = "refresh"


class Permission(StrEnum):
    # User & System
    USER_READ = "user:read"
    USER_MANAGE = "user:manage"
    AUDIT_READ = "audit:read"

    # Course & Project
    COURSE_CREATE = "course:create"
    COURSE_READ = "course:read"
    COURSE_UPDATE = "course:update"
    COURSE_MANAGE_MEMBERS = "course:manage_members"
    PROJECT_READ = "project:read"
    PROJECT_MANAGE = "project:manage"

    # Group
    GROUP_CREATE = "group:create"
    GROUP_READ = "group:read"
    GROUP_MANAGE_MEMBERS = "group:manage_members"

    # Rubric
    RUBRIC_READ = "rubric:read"
    RUBRIC_MANAGE = "rubric:manage"
    RUBRIC_PUBLISH = "rubric:publish"

    # Submission & Artifact
    SUBMISSION_CREATE = "submission:create"
    SUBMISSION_READ = "submission:read"
    SUBMISSION_UPLOAD = "submission:upload"
    SUBMISSION_SUBMIT = "submission:submit"

    # Pipeline & Evaluation
    PIPELINE_RUN = "pipeline:run"
    PIPELINE_READ = "pipeline:read"
    EVALUATION_READ = "evaluation:read"
    EVALUATION_OVERRIDE = "evaluation:override"
    EVALUATION_PUBLISH = "evaluation:publish"


ALL_PERMISSIONS: Final[frozenset[Permission]] = frozenset(Permission)

GLOBAL_ROLE_PERMISSIONS: Final[dict[GlobalRole, frozenset[Permission]]] = {
    GlobalRole.ADMIN: ALL_PERMISSIONS,
    GlobalRole.INSTRUCTOR: frozenset(
        {
            Permission.USER_READ,
            Permission.COURSE_CREATE,
        }
    ),
    GlobalRole.STUDENT: frozenset({Permission.USER_READ}),
    GlobalRole.USER: frozenset({Permission.USER_READ}),
}


@dataclass(frozen=True, slots=True)
class AuthenticatedUser:
    id: UUID
    email: str
    display_name: str
    global_role: GlobalRole
    is_active: bool
    permissions: frozenset[Permission]
    token_jti: str | None = None

    @property
    def is_admin(self) -> bool:
        return self.global_role == GlobalRole.ADMIN

    def has_permission(self, permission: Permission) -> bool:
        if self.is_admin:
            return True
        return permission in self.permissions

    def has_any_global_role(self, *roles: GlobalRole) -> bool:
        return self.global_role in roles


@dataclass(frozen=True, slots=True)
class TokenClaims:
    sub: UUID
    email: str
    display_name: str
    global_role: GlobalRole
    permissions: tuple[Permission, ...]
    token_type: TokenType
    jti: str
    iss: str
    iat: datetime
    exp: datetime


def _b64url_decode(segment: str) -> bytes:
    padding = "=" * (-len(segment) % 4)
    try:
        return base64.urlsafe_b64decode((segment + padding).encode("ascii"))
    except (ValueError, binascii.Error) as exc:
        raise AppError(ErrorCode.UNAUTHORIZED, "Invalid authentication token") from exc


def decode_jwt(
    token: str,
    secret_key: str,
    *,
    algorithm: str = "HS256",
    issuer: str | None = None,
) -> dict[str, Any]:
    digest_factory = _HASH_ALGORITHMS.get(algorithm)
    if digest_factory is None:
        raise ValueError(f"Unsupported JWT algorithm: {algorithm}")

    parts = token.strip().split(".")
    if len(parts) != 3 or not all(parts):
        raise AppError(ErrorCode.UNAUTHORIZED, "Invalid authentication token")

    header_segment, payload_segment, signature_segment = parts
    try:
        header = json.loads(_b64url_decode(header_segment).decode("utf-8"))
        payload = json.loads(_b64url_decode(payload_segment).decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise AppError(ErrorCode.UNAUTHORIZED, "Invalid authentication token") from exc

    if not isinstance(header, dict) or not isinstance(payload, dict):
        raise AppError(ErrorCode.UNAUTHORIZED, "Invalid authentication token")

    if header.get("alg") != algorithm:
        raise AppError(ErrorCode.UNAUTHORIZED, "Invalid authentication token algorithm")

    signing_input = f"{header_segment}.{payload_segment}".encode("ascii")
    expected_sig = hmac.new(
        secret_key.encode("utf-8"),
        signing_input,
        digest_factory,
    ).digest()
    actual_sig = _b64url_decode(signature_segment)
    if not hmac.compare_digest(expected_sig, actual_sig):
        raise AppError(ErrorCode.UNAUTHORIZED, "Invalid authentication token signature")

    for required_claim in ("sub", "exp", "iat", "iss", "token_type", "jti"):
        if required_claim not in payload:
            raise AppError(ErrorCode.UNAUTHORIZED, f"Missing required claim: {required_claim}")

    if issuer is not None and payload.get("iss") != issuer:
        raise AppError(ErrorCode.UNAUTHORIZED, "Invalid authentication token issuer")

    try:
        exp_ts = int(payload["exp"])
    except (TypeError, ValueError) as exc:
        raise AppError(ErrorCode.UNAUTHORIZED, "Invalid token expiration claim") from exc

    now_ts = int(datetime.now(UTC).timestamp())
    if now_ts >= exp_ts:
        raise AppError(ErrorCode.TOKEN_EXPIRED)

    return payload


def resolve_effective_permissions(global_role: GlobalRole) -> frozenset[Permission]:
    if global_role == GlobalRole.ADMIN:
        return ALL_PERMISSIONS
    return GLOBAL_ROLE_PERMISSIONS.get(global_role, frozenset())


def decode_access_token(
    token: str,
    settings: Settings,
    *,
    expected_type: TokenType | None = TokenType.ACCESS,
) -> TokenClaims:
    raw = decode_jwt(
        token,
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
        issuer=settings.jwt_issuer,
    )

    try:
        sub = UUID(str(raw["sub"]))
        token_type = TokenType(str(raw["token_type"]))
        global_role = GlobalRole(str(raw.get("global_role", GlobalRole.USER.value)))
        raw_perms = raw.get("permissions", [])
        if not isinstance(raw_perms, list):
            raise ValueError("Invalid permissions claim")
        valid_perm_values = Permission._value2member_map_
        permissions = tuple(
            Permission(str(p)) for p in raw_perms if str(p) in valid_perm_values
        )
        iat = datetime.fromtimestamp(int(raw["iat"]), tz=UTC)
        exp = datetime.fromtimestamp(int(raw["exp"]), tz=UTC)
        email = str(raw.get("email", ""))
        display_name = str(raw.get("display_name", ""))
        jti = str(raw["jti"])
        iss = str(raw["iss"])
    except (KeyError, ValueError, TypeError) as exc:
        raise AppError(ErrorCode.UNAUTHORIZED, "Malformed authentication token payload") from exc

    if expected_type is not None and token_type != expected_type:
        raise AppError(
            ErrorCode.UNAUTHORIZED,
            f"Expected {expected_type.value} token, got {token_type.value} token",
        )

    return TokenClaims(
        sub=sub,
        email=email,
        display_name=display_name,
        global_role=global_role,
        permissions=permissions,
        token_type=token_type,
        jti=jti,
        iss=iss,
        iat=iat,
        exp=exp,
    )
