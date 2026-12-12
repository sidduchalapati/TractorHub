from fastapi import APIRouter, Depends
from app.core.security import CurrentUser, get_current_user
from app.core.supabase_client import get_supabase_admin

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.get("")
async def list_notifications(current_user: CurrentUser = Depends(get_current_user)):
    sb = get_supabase_admin()
    res = (
        sb.table("notifications")
        .select("*")
        .eq("user_id", current_user.id)
        .order("created_at", desc=True)
        .limit(50)
        .execute()
    )
    unread = sum(1 for n in (res.data or []) if not n.get("is_read"))
    return {"items": res.data or [], "unread_count": unread}


@router.post("/mark-all-read")
async def mark_all_read(current_user: CurrentUser = Depends(get_current_user)):
    sb = get_supabase_admin()
    sb.table("notifications").update({"is_read": True}).eq("user_id", current_user.id).eq("is_read", False).execute()
    return {"message": "All notifications marked as read."}
