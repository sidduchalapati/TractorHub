from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from app.core.security import CurrentUser, require_admin
from app.core.supabase_client import get_supabase_admin

router = APIRouter(prefix="/admin", tags=["Admin Dashboard"])


class DealerVerificationDecision(BaseModel):
    status: str = Field(pattern="^(approved|rejected|suspended)$")
    notes: str = Field(default="", max_length=500)


@router.get("/stats")
async def get_admin_stats(admin: CurrentUser = Depends(require_admin)):
    sb = get_supabase_admin()
    users = sb.table("profiles").select("id", count="exact").execute()
    listings = sb.table("tractor_listings").select("id", count="exact").eq("status", "active").execute()
    equipment = sb.table("equipment_listings").select("id", count="exact").eq("status", "active").execute()
    dealers = sb.table("dealers").select("id", count="exact").execute()
    mechanics = sb.table("mechanics").select("id", count="exact").execute()
    posts = sb.table("posts").select("id", count="exact").eq("is_removed", False).execute()
    reports = sb.table("reports").select("id", count="exact").eq("status", "pending").execute()

    return {
        "total_users": users.count or 0,
        "active_tractor_listings": listings.count or 0,
        "active_equipment_listings": equipment.count or 0,
        "total_dealers": dealers.count or 0,
        "total_mechanics": mechanics.count or 0,
        "community_posts": posts.count or 0,
        "pending_reports": reports.count or 0,
    }


@router.get("/users")
async def list_users(admin: CurrentUser = Depends(require_admin)):
    sb = get_supabase_admin()
    res = sb.table("profiles").select("*, user_roles(role)").order("created_at", desc=True).limit(100).execute()
    return {"items": res.data or []}


@router.post("/users/{user_id}/suspend")
async def suspend_user(user_id: str, admin: CurrentUser = Depends(require_admin)):
    if user_id == admin.id:
        raise HTTPException(status_code=400, detail="Cannot suspend your own admin account.")
    sb = get_supabase_admin()
    sb.table("profiles").update({"account_status": "suspended"}).eq("id", user_id).execute()
    sb.table("admin_actions").insert(
        {"admin_id": admin.id, "action_type": "suspend_user", "target_type": "user", "target_id": user_id}
    ).execute()
    return {"message": "User suspended."}


@router.post("/users/{user_id}/restore")
async def restore_user(user_id: str, admin: CurrentUser = Depends(require_admin)):
    sb = get_supabase_admin()
    sb.table("profiles").update({"account_status": "active"}).eq("id", user_id).execute()
    sb.table("admin_actions").insert(
        {"admin_id": admin.id, "action_type": "restore_user", "target_type": "user", "target_id": user_id}
    ).execute()
    return {"message": "User restored."}


@router.post("/dealers/{dealer_id}/verify")
async def verify_dealer(
    dealer_id: str,
    payload: DealerVerificationDecision,
    admin: CurrentUser = Depends(require_admin),
):
    sb = get_supabase_admin()
    is_verified = payload.status == "approved"
    sb.table("dealers").update(
        {"is_verified": is_verified, "verification_status": payload.status}
    ).eq("id", dealer_id).execute()
    sb.table("admin_actions").insert(
        {
            "admin_id": admin.id,
            "action_type": f"dealer_{payload.status}",
            "target_type": "dealer",
            "target_id": dealer_id,
            "details": {"notes": payload.notes},
        }
    ).execute()
    return {"message": f"Dealer {payload.status}."}
