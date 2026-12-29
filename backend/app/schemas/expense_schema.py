"""Pydantic schemas for creating, updating, and returning expense records."""

from datetime import date, datetime
from decimal import Decimal, ROUND_HALF_UP

from pydantic import BaseModel, ConfigDict, Field, field_validator

EXPENSE_CATEGORIES: tuple[str, ...] = (
    "Food & Mess",
    "Hostel & Rent",
    "Transport",
    "Books & Academics",
    "Subscriptions",
    "Entertainment",
    "Shopping",
    "Health",
    "Miscellaneous",
)


class _ExpenseBase(BaseModel):
    """Shared validated fields for expense creation and updates."""

    title: str = Field(..., min_length=1, max_length=120, examples=["Mess Lunch"])
    amount: Decimal = Field(..., gt=0, le=Decimal("10000000.00"), examples=[120.50])
    category: str = Field(..., min_length=1, max_length=50, examples=["Food & Mess"])
    description: str | None = Field(default="", max_length=500, examples=["Afternoon thali"])
    expense_date: date = Field(..., examples=["2026-12-29"])

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Title cannot be empty.")
        return cleaned

    @field_validator("amount")
    @classmethod
    def quantize_amount(cls, value: Decimal) -> Decimal:
        rounded = value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        if rounded <= 0:
            raise ValueError("Amount must be greater than zero.")
        return rounded

    @field_validator("category")
    @classmethod
    def validate_category(cls, value: str) -> str:
        cleaned = value.strip()
        if cleaned not in EXPENSE_CATEGORIES:
            allowed = ", ".join(EXPENSE_CATEGORIES)
            raise ValueError(f"Invalid category. Choose one of: {allowed}")
        return cleaned

    @field_validator("description")
    @classmethod
    def clean_description(cls, value: str | None) -> str:
        if value is None:
            return ""
        return value.strip()


class ExpenseCreateRequest(_ExpenseBase):
    """Request body for POST /api/expenses."""


class ExpenseUpdateRequest(_ExpenseBase):
    """Request body for PUT /api/expenses/{expense_id}."""


class ExpenseResponse(BaseModel):
    """Serialized expense object returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    title: str
    amount: float
    category: str
    description: str | None
    expense_date: date
    created_at: datetime
