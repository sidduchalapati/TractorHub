from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from app.core.security import CurrentUser, get_current_user
from app.core.supabase_client import get_supabase_admin

router = APIRouter(prefix="/mechanics", tags=["Mechanics & Service Centres"])


class MechanicRegisterRequest(BaseModel):
    business_name: str = Field(min_length=2, max_length=120)
    mechanic_name: str = Field(min_length=2, max_length=120)
    phone: str = Field(min_length=8, max_length=20)
    state: str = Field(min_length=2, max_length=80)
    district: str = Field(min_length=2, max_length=80)
    city_town: Optional[str] = Field(default=None, max_length=80)
    service_categories: List[str] = Field(default=[])
    repair_description: Optional[str] = Field(default=None, max_length=1000)
    spare_parts_available: bool = False
    spare_parts_info: Optional[str] = Field(default=None, max_length=500)


@router.get("")
async def list_mechanics(
    state: Optional[str] = None,
    district: Optional[str] = None,
    search: Optional[str] = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=12, ge=1, le=50),
):
    sb = get_supabase_admin()
    q = sb.table("mechanics").select("*", count="exact")
    if state:
        q = q.ilike("state", f"%{state}%")
    if district:
        q = q.ilike("district", f"%{district}%")
    if search:
        q = q.ilike("business_name", f"%{search}%")

    start = (page - 1) * page_size
    end = start + page_size - 1
    res = q.order("average_rating", desc=True).range(start, end).execute()
    total = res.count or 0
    return {
        "items": res.data or [],
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": max(1, (total + page_size - 1) // page_size),
    }


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register_mechanic(
    payload: MechanicRegisterRequest,
    current_user: CurrentUser = Depends(get_current_user),
):
    sb = get_supabase_admin()
    data = payload.model_dump()
    data["user_id"] = current_user.id
    res = sb.table("mechanics").upsert(data, on_conflict="user_id").execute()
    sb.table("user_roles").upsert(
        {"user_id": current_user.id, "role": "mechanic"},
        on_conflict="user_id,role",
    ).execute()
    return res.data[0]
