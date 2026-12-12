from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from app.core.security import CurrentUser, get_current_user
from app.core.supabase_client import get_supabase_admin

router = APIRouter(prefix="/ownership", tags=["Tractor Owner Dashboard"])


class OwnedTractorCreate(BaseModel):
    brand_name: str = Field(min_length=2, max_length=80)
    model_name: str = Field(min_length=1, max_length=100)
    nickname: Optional[str] = Field(default=None, max_length=60)
    purchase_date: Optional[str] = None
    purchase_price_inr: Optional[float] = Field(default=None, ge=0)
    registration_number: Optional[str] = Field(default=None, max_length=40)
    warranty_expiry: Optional[str] = None
    current_hours: int = Field(default=0, ge=0)
    next_service_due_date: Optional[str] = None


class ServiceRecordCreate(BaseModel):
    owned_tractor_id: str
    service_date: str
    hours_at_service: Optional[int] = Field(default=None, ge=0)
    service_type: str = Field(min_length=2, max_length=100)
    mechanic_or_centre: Optional[str] = Field(default=None, max_length=120)
    notes: Optional[str] = Field(default=None, max_length=500)
    cost_inr: float = Field(default=0, ge=0)


class ExpenseCreate(BaseModel):
    owned_tractor_id: str
    expense_date: str
    category: str = Field(pattern="^(fuel|oil_filter|tyres|repairs|insurance|parts|other)$")
    amount_inr: float = Field(ge=0)
    description: Optional[str] = Field(default=None, max_length=300)


@router.get("/tractors")
async def list_owned_tractors(current_user: CurrentUser = Depends(get_current_user)):
    sb = get_supabase_admin()
    res = (
        sb.table("owned_tractors")
        .select("*")
        .eq("owner_id", current_user.id)
        .order("created_at", desc=True)
        .execute()
    )
    return {"items": res.data or []}


@router.post("/tractors", status_code=status.HTTP_201_CREATED)
async def add_owned_tractor(
    payload: OwnedTractorCreate,
    current_user: CurrentUser = Depends(get_current_user),
):
    sb = get_supabase_admin()
    data = payload.model_dump()
    data["owner_id"] = current_user.id
    res = sb.table("owned_tractors").insert(data).execute()
    return res.data[0]


@router.post("/service-records", status_code=status.HTTP_201_CREATED)
async def add_service_record(
    payload: ServiceRecordCreate,
    current_user: CurrentUser = Depends(get_current_user),
):
    sb = get_supabase_admin()
    tractor = (
        sb.table("owned_tractors")
        .select("owner_id")
        .eq("id", payload.owned_tractor_id)
        .maybe_single()
        .execute()
    )
    if not tractor.data or tractor.data["owner_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized for this tractor.")

    data = payload.model_dump()
    data["owner_id"] = current_user.id
    res = sb.table("service_records").insert(data).execute()
    return res.data[0]


@router.post("/expenses", status_code=status.HTTP_201_CREATED)
async def add_expense(
    payload: ExpenseCreate,
    current_user: CurrentUser = Depends(get_current_user),
):
    sb = get_supabase_admin()
    tractor = (
        sb.table("owned_tractors")
        .select("owner_id")
        .eq("id", payload.owned_tractor_id)
        .maybe_single()
        .execute()
    )
    if not tractor.data or tractor.data["owner_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized for this tractor.")

    data = payload.model_dump()
    data["owner_id"] = current_user.id
    res = sb.table("maintenance_expenses").insert(data).execute()
    return res.data[0]
