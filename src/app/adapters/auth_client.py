from typing import Any
from uuid import UUID

import httpx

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


class AuthClientAdapter:
    """Hybrid Auth Client: Stateless JWT check + optional remote check via Auth-Service."""

    def __init__(
        self,
        settings: Settings,
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        self.settings = settings
        self._http_client = http_client

    async def verify_token(self, token: str) -> AuthenticatedUser:
        # Step 1: Fast local stateless signature & expiration verification
        claims = decode_access_token(
            token,
            self.settings,
            expected_type=TokenType.ACCESS,
        )

        # Step 2: Optional remote introspection against Auth-Service (/api/v1/auth/verify)
        if self.settings.auth_verify_remote:
            return await self._verify_remote(token, fallback_jti=claims.jti)

        return AuthenticatedUser(
            id=claims.sub,
            email=claims.email,
            display_name=claims.display_name,
            global_role=claims.global_role,
            is_active=True,
            permissions=frozenset(claims.permissions)
            or resolve_effective_permissions(claims.global_role),
            token_jti=claims.jti,
        )

    async def _verify_remote(
        self,
        token: str,
        *,
        fallback_jti: str | None = None,
    ) -> AuthenticatedUser:
        base_url = self.settings.auth_service_url.rstrip("/")
        url = f"{base_url}/api/v1/auth/verify"

        try:
            if self._http_client is not None:
                response = await self._http_client.post(
                    url,
                    json={"access_token": token},
                    timeout=self.settings.auth_service_timeout_seconds,
                )
            else:
                async with httpx.AsyncClient(
                    timeout=self.settings.auth_service_timeout_seconds
                ) as client:
                    response = await client.post(
                        url,
                        json={"access_token": token},
                    )
        except httpx.HTTPError as exc:
            raise AppError(
                ErrorCode.SERVICE_UNAVAILABLE,
                "Authentication service is temporarily unreachable",
            ) from exc

        if response.status_code == 401:
            detail = self._extract_error_message(
                response,
                "Invalid or expired authentication token",
            )
            raise AppError(ErrorCode.UNAUTHORIZED, detail)
        if response.status_code == 403:
            detail = self._extract_error_message(
                response,
                "User account is deactivated or forbidden",
            )
            raise AppError(ErrorCode.FORBIDDEN, detail)
        if response.status_code != 200:
            raise AppError(
                ErrorCode.SERVICE_UNAVAILABLE,
                f"Authentication service returned unexpected HTTP {response.status_code}",
            )

        try:
            data: dict[str, Any] = response.json()
            user_data: dict[str, Any] = data["user"]
            user_id = UUID(str(user_data["id"]))
            email = str(user_data["email"])
            display_name = str(user_data["display_name"])
            global_role = GlobalRole(str(user_data.get("global_role", GlobalRole.USER.value)))
            is_active = bool(user_data.get("is_active", True))
            if not is_active:
                raise AppError(ErrorCode.FORBIDDEN, "User account is deactivated")
            raw_perms = user_data.get("permissions", [])
            valid_perm_values = Permission._value2member_map_
            permissions = frozenset(
                Permission(str(p)) for p in raw_perms if str(p) in valid_perm_values
            ) or resolve_effective_permissions(global_role)
            token_jti = data.get("token_jti") or fallback_jti
        except AppError:
            raise
        except (KeyError, ValueError, TypeError) as exc:
            raise AppError(
                ErrorCode.SERVICE_UNAVAILABLE,
                "Malformed verification response from authentication service",
            ) from exc

        return AuthenticatedUser(
            id=user_id,
            email=email,
            display_name=display_name,
            global_role=global_role,
            is_active=is_active,
            permissions=permissions,
            token_jti=str(token_jti) if token_jti else None,
        )

    @staticmethod
    def _extract_error_message(response: httpx.Response, default: str) -> str:
        try:
            payload = response.json()
            if isinstance(payload, dict) and isinstance(payload.get("message"), str):
                return str(payload["message"])
        except ValueError:
            pass
        return default
