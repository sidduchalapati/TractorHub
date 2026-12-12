from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from app.core.security import CurrentUser, get_current_user
from app.core.supabase_client import get_supabase_admin

router = APIRouter(prefix="/listings", tags=["Tractor Marketplace"])


class ListingCreateRequest(BaseModel):
    title: str = Field(min_length=5, max_length=150)
    listing_type: str = Field(pattern="^(new|used)$")
    brand_name: str = Field(min_length=2, max_length=80)
    model_name: str = Field(min_length=1, max_length=100)
    manufacturing_year: Optional[int] = Field(default=None, ge=1960, le=2030)
    condition: str = Field(pattern="^(new|like_new|good|fair|needs_repair)$")
    hours_used: Optional[int] = Field(default=None, ge=0)
    asking_price_inr: float = Field(ge=0)
    is_negotiable: bool = True
    description: Optional[str] = Field(default=None, max_length=2000)
    state: str = Field(min_length=2, max_length=80)
    district: str = Field(min_length=2, max_length=80)
    city_town: Optional[str] = Field(default=None, max_length=80)
    contact_preference: str = Field(default="chat", pattern="^(chat|phone|both)$")
    image_urls: List[str] = Field(default=[])


class ListingUpdateRequest(BaseModel):
    title: Optional[str] = Field(default=None, min_length=5, max_length=150)
    asking_price_inr: Optional[float] = Field(default=None, ge=0)
    is_negotiable: Optional[bool] = None
    description: Optional[str] = Field(default=None, max_length=2000)
    condition: Optional[str] = Field(default=None, pattern="^(new|like_new|good|fair|needs_repair)$")
    status: Optional[str] = Field(default=None, pattern="^(draft|active|paused|sold)$")


@router.get("")
async def list_tractor_listings(
    search: Optional[str] = None,
    listing_type: Optional[str] = None,
    brand_name: Optional[str] = None,
    state: Optional[str] = None,
    district: Optional[str] = None,
    condition: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    min_year: Optional[int] = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=12, ge=1, le=50),
):
    sb = get_supabase_admin()
    q = (
        sb.table("tractor_listings")
        .select("*, listing_images(image_url, is_primary), profiles(full_name, state, district)", count="exact")
        .eq("status", "active")
    )

    if search:
        q = q.ilike("title", f"%{search}%")
    if listing_type:
        q = q.eq("listing_type", listing_type)
    if brand_name:
        q = q.ilike("brand_name", f"%{brand_name}%")
    if state:
        q = q.ilike("state", f"%{state}%")
    if district:
        q = q.ilike("district", f"%{district}%")
    if condition:
        q = q.eq("condition", condition)
    if min_price is not None:
        q = q.gte("asking_price_inr", min_price)
    if max_price is not None:
        q = q.lte("asking_price_inr", max_price)
    if min_year is not None:
        q = q.gte("manufacturing_year", min_year)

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


@router.get("/my")
async def get_my_listings(current_user: CurrentUser = Depends(get_current_user)):
    sb = get_supabase_admin()
    res = (
        sb.table("tractor_listings")
        .select("*, listing_images(image_url, is_primary)")
        .eq("seller_id", current_user.id)
        .neq("status", "removed")
        .order("created_at", desc=True)
        .execute()
    )
    return {"items": res.data or []}


@router.get("/{listing_id}")
async def get_listing_detail(listing_id: str):
    sb = get_supabase_admin()
    res = (
        sb.table("tractor_listings")
        .select("*, listing_images(*), profiles(id, full_name, state, district, avatar_url)")
        .eq("id", listing_id)
        .maybe_single()
        .execute()
    )
    if not res.data:
        raise HTTPException(status_code=404, detail="Listing not found.")
    return res.data


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_listing(
    payload: ListingCreateRequest,
    current_user: CurrentUser = Depends(get_current_user),
):
    sb = get_supabase_admin()
    listing_data = payload.model_dump(exclude={"image_urls"})
    listing_data["seller_id"] = current_user.id
    listing_data["status"] = "active"

    res = sb.table("tractor_listings").insert(listing_data).execute()
    created = res.data[0]

    if payload.image_urls:
        images = [
            {
                "listing_id": created["id"],
                "image_url": url,
                "is_primary": idx == 0,
                "display_order": idx,
            }
            for idx, url in enumerate(payload.image_urls[:8])
        ]
        sb.table("listing_images").insert(images).execute()

    return created


@router.put("/{listing_id}")
async def update_listing(
    listing_id: str,
    payload: ListingUpdateRequest,
    current_user: CurrentUser = Depends(get_current_user),
):
    sb = get_supabase_admin()
    existing = (
        sb.table("tractor_listings")
        .select("seller_id")
        .eq("id", listing_id)
        .maybe_single()
        .execute()
    )
    if not existing.data:
        raise HTTPException(status_code=404, detail="Listing not found.")
    if existing.data["seller_id"] != current_user.id and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Not authorized to edit this listing.")

    updates = payload.model_dump(exclude_unset=True)
    if not updates:
        raise HTTPException(status_code=400, detail="No fields to update.")

    res = sb.table("tractor_listings").update(updates).eq("id", listing_id).execute()
    return res.data[0]


@router.delete("/{listing_id}")
async def delete_listing(
    listing_id: str,
    current_user: CurrentUser = Depends(get_current_user),
):
    sb = get_supabase_admin()
    existing = (
        sb.table("tractor_listings")
        .select("seller_id")
        .eq("id", listing_id)
        .maybe_single()
        .execute()
    )
    if not existing.data:
        raise HTTPException(status_code=404, detail="Listing not found.")
    if existing.data["seller_id"] != current_user.id and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Not authorized to delete this listing.")

    sb.table("tractor_listings").update({"status": "removed"}).eq("id", listing_id).execute()
    return {"message": "Listing removed."}


@router.post("/{listing_id}/favourite")
async def toggle_favourite(
    listing_id: str,
    current_user: CurrentUser = Depends(get_current_user),
):
    sb = get_supabase_admin()
    existing = (
        sb.table("listing_favourites")
        .select("id")
        .eq("user_id", current_user.id)
        .eq("listing_id", listing_id)
        .maybe_single()
        .execute()
    )
    if existing.data:
        sb.table("listing_favourites").delete().eq("id", existing.data["id"]).execute()
        return {"favourited": False}
    sb.table("listing_favourites").insert(
        {"user_id": current_user.id, "listing_id": listing_id}
    ).execute()
    return {"favourited": True}
