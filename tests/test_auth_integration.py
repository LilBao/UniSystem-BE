import base64
import hashlib
import hmac
import json
from datetime import UTC, datetime, timedelta
from typing import Any
from unittest.mock import AsyncMock
from uuid import UUID, uuid4

import httpx
import pytest
from httpx import ASGITransport, AsyncClient

from app.adapters.auth_client import AuthClientAdapter
from app.core.config import Settings
from app.core.error_codes import ErrorCode
from app.core.exceptions import AppError
from app.core.security import (
    AuthenticatedUser,
    GlobalRole,
    Permission,
    TokenType,
    decode_access_token,
    resolve_effective_permissions,
)
from app.dependencies import (
    get_auth_client,
    get_user_service,
)
from app.main import app
from app.models.academic_model import User
from app.services.common.user_service import UserService


def _b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _sign_hs256(
    payload: dict[str, Any],
    secret_key: str,
    algorithm: str = "HS256",
) -> str:
    header = {"alg": algorithm, "typ": "JWT"}
    h_seg = _b64url(json.dumps(header, separators=(",", ":"), sort_keys=True).encode("utf-8"))
    p_seg = _b64url(json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8"))
    sig = hmac.new(
        secret_key.encode("utf-8"),
        f"{h_seg}.{p_seg}".encode("ascii"),
        hashlib.sha256,
    ).digest()
    return f"{h_seg}.{p_seg}.{_b64url(sig)}"


def _make_auth_token(
    *,
    settings: Settings,
    user_id: UUID | None = None,
    email: str = "instructor@example.test",
    display_name: str = "Instructor",
    global_role: GlobalRole = GlobalRole.INSTRUCTOR,
    token_type: TokenType = TokenType.ACCESS,
    expires_delta_seconds: int = 3600,
    issuer: str | None = None,
) -> str:
    now = datetime.now(UTC)
    exp = now + timedelta(seconds=expires_delta_seconds)
    payload: dict[str, Any] = {
        "sub": str(user_id or uuid4()),
        "email": email,
        "display_name": display_name,
        "global_role": global_role.value,
        "permissions": sorted(p.value for p in resolve_effective_permissions(global_role)),
        "token_type": token_type.value,
        "jti": str(uuid4()),
        "iss": issuer if issuer is not None else settings.jwt_issuer,
        "iat": int(now.timestamp()),
        "exp": int(exp.timestamp()),
    }
    return _sign_hs256(payload, settings.jwt_secret_key, settings.jwt_algorithm)


@pytest.fixture
def auth_settings() -> Settings:
    return Settings(
        app_env="test",
        auth_service_url="http://auth-service.test:8001",
        auth_verify_remote=False,
        auth_enforced=False,
        jwt_secret_key="unisystem-dev-jwt-secret-key-change-in-production-32b",
        jwt_algorithm="HS256",
        jwt_issuer="unisystem-api",
    )


def test_decode_access_token_valid_and_errors(auth_settings: Settings) -> None:
    uid = uuid4()
    token = _make_auth_token(
        settings=auth_settings,
        user_id=uid,
        email="student@example.test",
        display_name="Student",
        global_role=GlobalRole.STUDENT,
    )
    claims = decode_access_token(token, auth_settings)
    assert claims.sub == uid
    assert claims.email == "student@example.test"
    assert claims.global_role == GlobalRole.STUDENT
    assert Permission.USER_READ in claims.permissions

    expired = _make_auth_token(settings=auth_settings, expires_delta_seconds=-10)
    with pytest.raises(AppError) as exc_expired:
        decode_access_token(expired, auth_settings)
    assert exc_expired.value.code == ErrorCode.TOKEN_EXPIRED

    refresh_tok = _make_auth_token(settings=auth_settings, token_type=TokenType.REFRESH)
    with pytest.raises(AppError) as exc_refresh:
        decode_access_token(refresh_tok, auth_settings, expected_type=TokenType.ACCESS)
    assert exc_refresh.value.code == ErrorCode.UNAUTHORIZED

    wrong_issuer = _make_auth_token(settings=auth_settings, issuer="other-issuer")
    with pytest.raises(AppError) as exc_issuer:
        decode_access_token(wrong_issuer, auth_settings)
    assert exc_issuer.value.code == ErrorCode.UNAUTHORIZED


@pytest.mark.asyncio
async def test_auth_client_stateless_and_remote_modes(auth_settings: Settings) -> None:
    uid = uuid4()
    token = _make_auth_token(
        settings=auth_settings,
        user_id=uid,
        email="admin@example.test",
        display_name="Admin User",
        global_role=GlobalRole.ADMIN,
    )

    # 1. Stateless verification
    stateless_client = AuthClientAdapter(auth_settings)
    user = await stateless_client.verify_token(token)
    assert user.id == uid
    assert user.is_admin
    assert user.has_permission(Permission.COURSE_CREATE)

    # 2. Remote verification (mock HTTP 200 from UniSystem-Auth /api/v1/auth/verify)
    remote_settings = auth_settings.model_copy(update={"auth_verify_remote": True})

    def _handler_ok(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/api/v1/auth/verify"
        return httpx.Response(
            200,
            json={
                "valid": True,
                "token_jti": "remote-jti-1",
                "user": {
                    "id": str(uid),
                    "email": "admin@example.test",
                    "display_name": "Admin Updated",
                    "global_role": "admin",
                    "is_active": True,
                    "permissions": ["user:read", "user:manage"],
                },
            },
        )

    async with httpx.AsyncClient(transport=httpx.MockTransport(_handler_ok)) as http_client:
        remote_client = AuthClientAdapter(remote_settings, http_client=http_client)
        verified = await remote_client.verify_token(token)
        assert verified.id == uid
        assert verified.display_name == "Admin Updated"
        assert verified.token_jti == "remote-jti-1"

    # 3. Remote verification returning 403 (deactivated user)
    def _handler_forbidden(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            403,
            json={"code": "forbidden", "message": "User account is deactivated"},
        )

    async with httpx.AsyncClient(transport=httpx.MockTransport(_handler_forbidden)) as http_client:
        remote_client = AuthClientAdapter(remote_settings, http_client=http_client)
        with pytest.raises(AppError) as exc_forbidden:
            await remote_client.verify_token(token)
        assert exc_forbidden.value.code == ErrorCode.FORBIDDEN


@pytest.mark.asyncio
async def test_users_me_endpoint_syncs_authenticated_user(auth_settings: Settings) -> None:
    uid = uuid4()
    now = datetime.now(UTC)
    token = _make_auth_token(
        settings=auth_settings,
        user_id=uid,
        email="new-user@example.test",
        display_name="New Auth User",
        global_role=GlobalRole.STUDENT,
    )

    mock_repo = AsyncMock()
    mock_repo.upsert_from_auth.return_value = User(
        id=uid,
        email="new-user@example.test",
        display_name="New Auth User",
        global_role="student",
        is_active=True,
        created_at=now,
        updated_at=now,
    )
    user_service = UserService(mock_repo)

    app.dependency_overrides[get_auth_client] = lambda: AuthClientAdapter(auth_settings)
    app.dependency_overrides[get_user_service] = lambda: user_service
    try:
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            # Missing token -> 401
            unauth = await client.get("/api/v1/users/me")
            assert unauth.status_code == 401

            # Valid JWT from Auth service -> 200 and JIT upsert called
            authed = await client.get(
                "/api/v1/users/me",
                headers={"Authorization": f"Bearer {token}"},
            )
            assert authed.status_code == 200
            body = authed.json()
            assert body["id"] == str(uid)
            assert body["email"] == "new-user@example.test"
            assert body["global_role"] == "student"
            mock_repo.upsert_from_auth.assert_awaited_once()
    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_health_endpoint() -> None:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/health")
        assert resp.status_code == 200
        assert resp.json() == {"status": "ok"}


def test_authenticated_user_role_and_permission_helpers() -> None:
    user = AuthenticatedUser(
        id=uuid4(),
        email="inst@example.test",
        display_name="Instructor",
        global_role=GlobalRole.INSTRUCTOR,
        is_active=True,
        permissions=resolve_effective_permissions(GlobalRole.INSTRUCTOR),
    )
    assert not user.is_admin
    assert user.has_permission(Permission.COURSE_CREATE)
    assert not user.has_permission(Permission.USER_MANAGE)
    assert user.has_any_global_role(GlobalRole.INSTRUCTOR, GlobalRole.ADMIN)
