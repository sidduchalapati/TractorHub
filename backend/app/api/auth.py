from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from app.core.security import CurrentUser, get_current_user
from app.core.supabase_client import get_supabase_admin
from app.core.logging import logger
from app.schemas.auth import ProfileResponse, RegisterRequest
from app.schemas.common import MessageResponse

router = APIRouter(prefix="/auth", tags=["Authentication"])

ALLOWED_SELF_ROLES = {
    "registered_user",
    "farmer",
    "tractor_owner",
    "buyer",
    "seller",
    "dealer",
    "mechanic",
}


@router.post("/complete-profile", response_model=ProfileResponse, status_code=status.HTTP_201_CREATED)
async def complete_profile_after_signup(
    payload: RegisterRequest,
    current_user: CurrentUser = Depends(get_current_user),
):
    """
    Create or update the user's profile and assign permitted default roles
    after Supabase Auth signup. Never allows self-assignment of 'admin'.
    """
    sb = get_supabase_admin()

    # Sanitize roles: always include registered_user, never allow admin
    requested_roles: List[str] = ["registered_user"]
    for r in payload.account_types:
        if r in ALLOWED_SELF_ROLES and r not in requested_roles:
            requested_roles.append(r)

    profile_data = {
        "id": current_user.id,
        "full_name": payload.full_name,
        "email": current_user.email or str(payload.email),
        "mobile_number": payload.mobile_number,
        "state": payload.state,
        "district": payload.district,
        "preferred_language": payload.preferred_language,
        "account_status": "active",
    }

    try:
        sb.table("profiles").upsert(profile_data).execute()
        for role in requested_roles:
            sb.table("user_roles").upsert(
                {"user_id": current_user.id, "role": role},
                on_conflict="user_id,role",
            ).execute()
    except Exception as exc:
        logger.error("Failed to complete profile for %s: %s", current_user.id, exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not initialize user profile.",
        )

    return ProfileResponse(**profile_data, roles=requested_roles)


@router.get("/me", response_model=ProfileResponse)
async def get_my_profile(current_user: CurrentUser = Depends(get_current_user)):
    """Return the authenticated user's profile and roles."""
    sb = get_supabase_admin()
    res = (
        sb.table("profiles")
        .select("*")
        .eq("id", current_user.id)
        .maybe_single()
        .execute()
    )
    if not res.data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found. Please complete registration.",
        )
    return ProfileResponse(**res.data, roles=current_user.roles)


@router.get("/verify", response_model=MessageResponse)
async def verify_session(current_user: CurrentUser = Depends(get_current_user)):
    """Verify that the current bearer token is valid."""
    return MessageResponse(message="Session valid", detail=current_user.id)
