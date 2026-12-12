from fastapi import APIRouter, Depends, HTTPException, status
from app.core.security import CurrentUser, get_current_user
from app.core.supabase_client import get_supabase_admin
from app.schemas.auth import ProfileResponse, ProfileUpdateRequest

router = APIRouter(prefix="/profiles", tags=["Profiles"])


@router.put("/me", response_model=ProfileResponse)
async def update_my_profile(
    payload: ProfileUpdateRequest,
    current_user: CurrentUser = Depends(get_current_user),
):
    """Update the authenticated user's own profile."""
    updates = payload.model_dump(exclude_unset=True)
    if not updates:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields provided to update.",
        )

    sb = get_supabase_admin()
    res = (
        sb.table("profiles")
        .update(updates)
        .eq("id", current_user.id)
        .execute()
    )
    if not res.data:
        raise HTTPException(status_code=404, detail="Profile not found.")
    return ProfileResponse(**res.data[0], roles=current_user.roles)


@router.get("/{user_id}", response_model=dict)
async def get_public_profile(user_id: str):
    """View public profile information for a user."""
    sb = get_supabase_admin()
    res = (
        sb.table("profiles")
        .select("id, full_name, state, district, avatar_url, bio, created_at")
        .eq("id", user_id)
        .eq("account_status", "active")
        .maybe_single()
        .execute()
    )
    if not res.data:
        raise HTTPException(status_code=404, detail="User profile not found.")
    return res.data
