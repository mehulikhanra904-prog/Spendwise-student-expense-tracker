"""Pydantic schemas for monthly budgets, utilization metrics, and warnings."""

from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from typing import Literal

from pydantic import BaseModel, Field, field_validator

WarningLevel = Literal["safe", "warning", "exceeded"]


class BudgetCreateRequest(BaseModel):
    """Request body for POST /api/budget."""

    monthly_limit: Decimal = Field(
        ...,
        gt=0,
        le=Decimal("10000000.00"),
        examples=[8000.00],
    )
    month: int = Field(..., ge=1, le=12, examples=[12])
    year: int = Field(..., ge=2000, le=2100, examples=[2026])

    @field_validator("monthly_limit")
    @classmethod
    def quantize_limit(cls, value: Decimal) -> Decimal:
        rounded = value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        if rounded <= 0:
            raise ValueError("Monthly limit must be greater than zero.")
        return rounded


class BudgetUpdateRequest(BaseModel):
    """Request body for PUT /api/budget/{budget_id}."""

    monthly_limit: Decimal = Field(
        ...,
        gt=0,
        le=Decimal("10000000.00"),
        examples=[10000.00],
    )

    @field_validator("monthly_limit")
    @classmethod
    def quantize_limit(cls, value: Decimal) -> Decimal:
        rounded = value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        if rounded <= 0:
            raise ValueError("Monthly limit must be greater than zero.")
        return rounded


class BudgetStatusResponse(BaseModel):
    """Monthly budget record enriched with real spending and utilization metrics."""

    id: int
    user_id: int
    monthly_limit: float
    month: int
    year: int
    total_spent: float
    remaining_balance: float
    utilization_percent: float
    warning_level: WarningLevel
    warning_message: str
    created_at: datetime


class BudgetOverviewResponse(BaseModel):
    """Response for GET /api/budget combining active period and saved history."""

    selected_month: int
    selected_year: int
    total_spent: float
    active_budget: BudgetStatusResponse | None
    budgets: list[BudgetStatusResponse]
