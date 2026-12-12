from typing import List, Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel
from app.core.supabase_client import get_supabase_admin, get_supabase_anon
from app.core.logging import logger

bearer_scheme = HTTPBearer(auto_error=False)


class CurrentUser(BaseModel):
    id: str
    email: str
    roles: List[str] = []
    account_status: str = "active"

    @property
    def is_admin(self) -> bool:
        return "admin" in self.roles

    def has_role(self, role: str) -> bool:
        return role in self.roles or self.is_admin


async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
) -> CurrentUser:
    """Verify Supabase JWT and load user roles from database."""
    if not credentials or not credentials.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication credentials required.",
        )

    token = credentials.credentials
    try:
        sb = get_supabase_admin()
        user_resp = sb.auth.get_user(token)
        if not user_resp or not user_resp.user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired authentication token.",
            )
        user = user_resp.user
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Token verification failed: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials.",
        )

    # Load roles and account status from database
    try:
        admin_sb = get_supabase_admin()
        profile_res = (
            admin_sb.table("profiles")
            .select("account_status")
            .eq("id", user.id)
            .maybe_single()
            .execute()
        )
        account_status = (
            profile_res.data.get("account_status", "active")
            if profile_res.data
            else "active"
        )
        if account_status == "suspended":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Your account has been suspended.",
            )

        roles_res = (
            admin_sb.table("user_roles")
            .select("role")
            .eq("user_id", user.id)
            .execute()
        )
        roles = [r["role"] for r in (roles_res.data or [])]
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Failed to load user roles for %s: %s", user.id, exc)
        roles = ["registered_user"]
        account_status = "active"

    return CurrentUser(
        id=user.id,
        email=user.email or "",
        roles=roles,
        account_status=account_status,
    )


async def get_optional_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
) -> Optional[CurrentUser]:
    """Return CurrentUser if authenticated, otherwise None."""
    if not credentials:
        return None
    try:
        return await get_current_user(credentials)
    except HTTPException:
        return None


def require_roles(*allowed_roles: str):
    """Dependency factory enforcing that the user has at least one of the allowed roles."""

    async def _role_checker(user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
        if user.is_admin:
            return user
        if not any(role in user.roles for role in allowed_roles):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient permissions. Required role: {', '.join(allowed_roles)}.",
            )
        return user

    return _role_checker


async def require_admin(user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
    """Strict server-side admin check."""
    if not user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator privileges required.",
        )
    return user
