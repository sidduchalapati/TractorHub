from fastapi import APIRouter
from pydantic import BaseModel, Field

router = APIRouter(prefix="/calculators", tags=["Calculators & Tools"])


class EMICalcRequest(BaseModel):
    principal_inr: float = Field(gt=0, description="Loan principal amount in INR")
    annual_interest_rate: float = Field(ge=0, le=50, description="Annual interest rate (%)")
    tenure_months: int = Field(ge=1, le=120, description="Loan duration in months")


class EMICalcResponse(BaseModel):
    monthly_emi_inr: float
    total_repayment_inr: float
    total_interest_inr: float
    principal_inr: float
    disclaimer: str = "Estimate only. Actual financing terms depend on the lender."


@router.post("/emi", response_model=EMICalcResponse)
async def calculate_emi(payload: EMICalcRequest):
    """Calculate estimated monthly tractor loan EMI, total repayment, and total interest."""
    p = payload.principal_inr
    n = payload.tenure_months
    r = (payload.annual_interest_rate / 12.0) / 100.0

    if r == 0:
        emi = p / n
    else:
        factor = (1 + r) ** n
        emi = (p * r * factor) / (factor - 1)

    total_repayment = emi * n
    total_interest = total_repayment - p

    return EMICalcResponse(
        monthly_emi_inr=round(emi, 2),
        total_repayment_inr=round(total_repayment, 2),
        total_interest_inr=round(total_interest, 2),
        principal_inr=round(p, 2),
    )


class RunningCostRequest(BaseModel):
    fuel_consumption_liters_per_hour: float = Field(gt=0)
    diesel_price_per_liter_inr: float = Field(gt=0)
    hours_per_year: float = Field(gt=0)
    annual_maintenance_inr: float = Field(ge=0)
    operator_cost_per_hour_inr: float = Field(ge=0, default=0)


@router.post("/running-cost")
async def calculate_running_cost(payload: RunningCostRequest):
    """Calculate estimated annual and per-hour tractor running cost."""
    fuel_cost_per_hour = payload.fuel_consumption_liters_per_hour * payload.diesel_price_per_liter_inr
    annual_fuel_cost = fuel_cost_per_hour * payload.hours_per_year
    annual_operator_cost = payload.operator_cost_per_hour_inr * payload.hours_per_year
    total_annual_cost = annual_fuel_cost + payload.annual_maintenance_inr + annual_operator_cost
    cost_per_hour = total_annual_cost / payload.hours_per_year

    return {
        "fuel_cost_per_hour_inr": round(fuel_cost_per_hour, 2),
        "annual_fuel_cost_inr": round(annual_fuel_cost, 2),
        "annual_maintenance_inr": round(payload.annual_maintenance_inr, 2),
        "annual_operator_cost_inr": round(annual_operator_cost, 2),
        "total_annual_cost_inr": round(total_annual_cost, 2),
        "total_cost_per_hour_inr": round(cost_per_hour, 2),
        "disclaimer": "Estimate only. Actual costs vary by soil, load, and local diesel prices.",
    }
