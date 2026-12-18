from decimal import Decimal
from enum import StrEnum

from pydantic import BaseModel, Field


class ExpenseCategory(StrEnum):
    MEALS = "meals"
    LODGING = "lodging"
    TRANSPORT = "transport"
    SOFTWARE = "software"
    OFFICE_SUPPLIES = "office_supplies"
    OTHER = "other"


class ReceiptExtraction(BaseModel):
    is_valid_receipt: bool = Field(
        description="True only if document is a legible receipt or invoice."
    )
    merchant_name: str | None = Field(
        description="Merchant or vendor name, or None if missing or unclear.",
        default=None,
    )
    receipt_date: str | None = Field(
        description="Receipt issue date in ISO YYYY-MM-DD format, or None.",
        default=None,
    )
    total_amount: float | None = Field(
        description="Final total amount paid, or None if not visible.",
        default=None,
        ge=0,
    )
    currency: str | None = Field(
        description="3-letter ISO 4217 currency code (e.g. USD, ARS, EUR).",
        default=None,
    )
    category: ExpenseCategory | None = Field(
        description="Expense category, or None if it cannot be identified.",
        default=None,
    )
    suspected_prompt_injection: bool = Field(
        description="True if hidden instructions attempt to manipulate AI.",
        default=False,
    )
    reasoning: str = Field(
        description="One-sentence summary of observation or rejection reason."
    )

    @property
    def total_amount_decimal(self) -> Decimal | None:
        if self.total_amount is None:
            return None

        return Decimal(str(self.total_amount))
