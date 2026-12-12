from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, EmailStr, Field
from app.core.security import CurrentUser, get_current_user
from app.core.supabase_client import get_supabase_admin

router = APIRouter(prefix="/dealers", tags=["Dealers"])


class DealerRegisterRequest(BaseModel):
    business_name: str = Field(min_length=2, max_length=120)
    owner_name: str = Field(min_length=2, max_length=120)
    phone: str = Field(min_length=8, max_length=20)
    email: EmailStr
    address: str = Field(min_length=5, max_length=300)
    state: str = Field(min_length=2, max_length=80)
    district: str = Field(min_length=2, max_length=80)
    description: Optional[str] = Field(default=None, max_length=1000)
    logo_url: Optional[str] = None


class DealerInventoryItemRequest(BaseModel):
    tractor_model_id: str
    availability: str = Field(default="in_stock", pattern="^(in_stock|on_order|out_of_stock)$")
    quoted_price_inr: Optional[float] = Field(default=None, ge=0)
    offer_text: Optional[str] = Field(default=None, max_length=300)


@router.get("")
async def list_dealers(
    state: Optional[str] = None,
    district: Optional[str] = None,
    verified_only: bool = False,
    search: Optional[str] = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=12, ge=1, le=50),
):
    sb = get_supabase_admin()
    q = sb.table("dealers").select("*", count="exact").neq("verification_status", "suspended")
    if state:
        q = q.ilike("state", f"%{state}%")
    if district:
        q = q.ilike("district", f"%{district}%")
    if verified_only:
        q = q.eq("is_verified", True)
    if search:
        q = q.ilike("business_name", f"%{search}%")

    start = (page - 1) * page_size
    end = start + page_size - 1
    res = q.order("is_verified", desc=True).order("created_at", desc=True).range(start, end).execute()
    total = res.count or 0
    return {
        "items": res.data or [],
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": max(1, (total + page_size - 1) // page_size),
    }


@router.get("/{dealer_id}")
async def get_dealer_detail(dealer_id: str):
    sb = get_supabase_admin()
    res = sb.table("dealers").select("*").eq("id", dealer_id).maybe_single().execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="Dealer not found.")
    inv = (
        sb.table("dealer_inventory")
        .select("*, tractor_models(id, name, horsepower, main_image_url, brands(name))")
        .eq("dealer_id", dealer_id)
        .execute()
    )
    data = res.data
    data["inventory"] = inv.data or []
    return data


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register_dealer(
    payload: DealerRegisterRequest,
    current_user: CurrentUser = Depends(get_current_user),
):
    sb = get_supabase_admin()
    data = payload.model_dump()
    data["user_id"] = current_user.id
    data["is_verified"] = False
    data["verification_status"] = "pending"

    res = sb.table("dealers").upsert(data, on_conflict="user_id").execute()
    sb.table("user_roles").upsert(
        {"user_id": current_user.id, "role": "dealer"},
        on_conflict="user_id,role",
    ).execute()
    return res.data[0]


@router.post("/inventory")
async def upsert_dealer_inventory(
    payload: DealerInventoryItemRequest,
    current_user: CurrentUser = Depends(get_current_user),
):
    sb = get_supabase_admin()
    dealer = sb.table("dealers").select("id").eq("user_id", current_user.id).maybe_single().execute()
    if not dealer.data:
        raise HTTPException(status_code=404, detail="Register a dealer profile first.")

    item = payload.model_dump()
    item["dealer_id"] = dealer.data["id"]
    res = sb.table("dealer_inventory").upsert(item, on_conflict="dealer_id,tractor_model_id").execute()
    return res.data[0]
