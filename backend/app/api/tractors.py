from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from app.core.security import CurrentUser, get_current_user
from app.core.supabase_client import get_supabase_admin

router = APIRouter(prefix="/tractors", tags=["Tractor Catalogue & Comparison"])


class SaveComparisonRequest(BaseModel):
    title: Optional[str] = Field(default=None, max_length=120)
    tractor_model_ids: List[str] = Field(min_length=2, max_length=3)


@router.get("/brands")
async def list_brands(popular_only: bool = False):
    sb = get_supabase_admin()
    q = sb.table("brands").select("*").order("name")
    if popular_only:
        q = q.eq("is_popular", True)
    res = q.execute()
    return {"items": res.data or []}


@router.get("/models")
async def list_tractor_models(
    search: Optional[str] = None,
    brand_id: Optional[str] = None,
    min_hp: Optional[float] = None,
    max_hp: Optional[float] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    drive_type: Optional[str] = None,
    transmission: Optional[str] = None,
    min_lifting_kg: Optional[int] = None,
    featured_only: bool = False,
    sort_by: str = Query(default="name", pattern="^(name|price_asc|price_desc|hp_asc|hp_desc)$"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=12, ge=1, le=50),
):
    sb = get_supabase_admin()
    q = sb.table("tractor_models").select("*, brands(name, slug, logo_url)", count="exact")

    if brand_id:
        q = q.eq("brand_id", brand_id)
    if min_hp is not None:
        q = q.gte("horsepower", min_hp)
    if max_hp is not None:
        q = q.lte("horsepower", max_hp)
    if min_price is not None:
        q = q.gte("price_min_inr", min_price)
    if max_price is not None:
        q = q.lte("price_max_inr", max_price)
    if drive_type:
        q = q.ilike("drive_type", f"%{drive_type}%")
    if transmission:
        q = q.ilike("transmission_type", f"%{transmission}%")
    if min_lifting_kg is not None:
        q = q.gte("lifting_capacity_kg", min_lifting_kg)
    if featured_only:
        q = q.eq("is_featured", True)
    if search:
        q = q.ilike("name", f"%{search}%")

    if sort_by == "price_asc":
        q = q.order("price_min_inr", desc=False)
    elif sort_by == "price_desc":
        q = q.order("price_min_inr", desc=True)
    elif sort_by == "hp_asc":
        q = q.order("horsepower", desc=False)
    elif sort_by == "hp_desc":
        q = q.order("horsepower", desc=True)
    else:
        q = q.order("name", desc=False)

    start = (page - 1) * page_size
    end = start + page_size - 1
    res = q.range(start, end).execute()
    total = res.count or 0
    total_pages = max(1, (total + page_size - 1) // page_size)

    return {
        "items": res.data or [],
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
    }


@router.get("/models/{model_id}")
async def get_tractor_model_detail(model_id: str):
    sb = get_supabase_admin()
    res = (
        sb.table("tractor_models")
        .select("*, brands(id, name, slug, logo_url), tractor_specifications(*), tractor_images(*)")
        .eq("id", model_id)
        .maybe_single()
        .execute()
    )
    if not res.data:
        raise HTTPException(status_code=404, detail="Tractor model not found.")

    dealers_res = (
        sb.table("dealer_inventory")
        .select("availability, quoted_price_inr, offer_text, dealers(id, business_name, state, district, is_verified)")
        .eq("tractor_model_id", model_id)
        .execute()
    )
    data = res.data
    data["dealer_availability"] = dealers_res.data or []
    return data


@router.get("/compare")
async def compare_tractors(ids: str = Query(..., description="Comma-separated 2 or 3 tractor model UUIDs")):
    model_ids = [i.strip() for i in ids.split(",") if i.strip()]
    if len(model_ids) < 2 or len(model_ids) > 3:
        raise HTTPException(status_code=400, detail="Provide 2 or 3 tractor model IDs to compare.")

    sb = get_supabase_admin()
    res = (
        sb.table("tractor_models")
        .select("*, brands(name, slug), tractor_specifications(*)")
        .in_("id", model_ids)
        .execute()
    )
    return {"models": res.data or []}


@router.post("/comparisons/save", status_code=201)
async def save_comparison(
    payload: SaveComparisonRequest,
    current_user: CurrentUser = Depends(get_current_user),
):
    sb = get_supabase_admin()
    res = (
        sb.table("saved_comparisons")
        .insert(
            {
                "user_id": current_user.id,
                "title": payload.title or "Saved Comparison",
                "tractor_model_ids": payload.tractor_model_ids,
            }
        )
        .execute()
    )
    return res.data[0]


@router.get("/comparisons/saved")
async def list_saved_comparisons(current_user: CurrentUser = Depends(get_current_user)):
    sb = get_supabase_admin()
    res = (
        sb.table("saved_comparisons")
        .select("*")
        .eq("user_id", current_user.id)
        .order("created_at", desc=True)
        .execute()
    )
    return {"items": res.data or []}
