from decimal import Decimal
from enum import StrEnum

from pydantic import BaseModel


class AuditStatus(StrEnum):
    APPROVED = "approved"
    REJECTED = "rejected"
    PENDING_HUMAN_REVIEW = "pending_human_review"


class AuditResult(BaseModel):
    report_id: int | None = None
    status: AuditStatus
    amount_original: Decimal | None = None
    currency: str | None = None
    amount_usd: Decimal | None = None
    policy_citation: str | None = None
    suspected_prompt_injection: bool = False
    reasoning: str
