from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from app.core.security import CurrentUser, get_current_user
from app.core.supabase_client import get_supabase_admin

router = APIRouter(prefix="/equipment", tags=["Equipment Marketplace"])


class EquipmentListingCreate(BaseModel):
    category_id: str
    title: str = Field(min_length=4, max_length=150)
    brand_name: Optional[str] = Field(default=None, max_length=80)
    condition: str = Field(pattern="^(new|like_new|good|fair)$")
    asking_price_inr: float = Field(ge=0)
    compatible_hp_range: Optional[str] = Field(default=None, max_length=60)
    description: Optional[str] = Field(default=None, max_length=2000)
    state: str = Field(min_length=2, max_length=80)
    district: str = Field(min_length=2, max_length=80)
    image_urls: List[str] = Field(default=[])


@router.get("/categories")
async def list_categories():
    sb = get_supabase_admin()
    res = sb.table("equipment_categories").select("*").order("name").execute()
    return {"items": res.data or []}


@router.get("/listings")
async def list_equipment_listings(
    category_id: Optional[str] = None,
    search: Optional[str] = None,
    state: Optional[str] = None,
    district: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=12, ge=1, le=50),
):
    sb = get_supabase_admin()
    q = (
        sb.table("equipment_listings")
        .select("*, equipment_categories(name, slug), profiles(full_name, state, district)", count="exact")
        .eq("status", "active")
    )
    if category_id:
        q = q.eq("category_id", category_id)
    if search:
        q = q.ilike("title", f"%{search}%")
    if state:
        q = q.ilike("state", f"%{state}%")
    if district:
        q = q.ilike("district", f"%{district}%")
    if min_price is not None:
        q = q.gte("asking_price_inr", min_price)
    if max_price is not None:
        q = q.lte("asking_price_inr", max_price)

    start = (page - 1) * page_size
    end = start + page_size - 1
    res = q.order("created_at", desc=True).range(start, end).execute()
    total = res.count or 0
    return {
        "items": res.data or [],
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": max(1, (total + page_size - 1) // page_size),
    }


@router.post("/listings", status_code=status.HTTP_201_CREATED)
async def create_equipment_listing(
    payload: EquipmentListingCreate,
    current_user: CurrentUser = Depends(get_current_user),
):
    sb = get_supabase_admin()
    data = payload.model_dump()
    data["seller_id"] = current_user.id
    data["status"] = "active"
    res = sb.table("equipment_listings").insert(data).execute()
    return res.data[0]


@router.delete("/listings/{listing_id}")
async def delete_equipment_listing(
    listing_id: str,
    current_user: CurrentUser = Depends(get_current_user),
):
    sb = get_supabase_admin()
    existing = sb.table("equipment_listings").select("seller_id").eq("id", listing_id).maybe_single().execute()
    if not existing.data:
        raise HTTPException(status_code=404, detail="Equipment listing not found.")
    if existing.data["seller_id"] != current_user.id and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Not authorized.")
    sb.table("equipment_listings").update({"status": "removed"}).eq("id", listing_id).execute()
    return {"message": "Equipment listing removed."}
