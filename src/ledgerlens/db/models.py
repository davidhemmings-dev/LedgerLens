from datetime import datetime
from decimal import Decimal

from pgvector.sqlalchemy import Vector
from sqlalchemy import DateTime, Numeric, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from ledgerlens.config import EMBEDDING_DIMENSIONS
from ledgerlens.db.session import Base


class PolicyChunk(Base):
    __tablename__ = "policy_chunks"

    id: Mapped[int] = mapped_column(primary_key=True)
    source_document: Mapped[str]
    section: Mapped[str]
    chunk_index: Mapped[int]
    content: Mapped[str] = mapped_column(Text)
    embedding: Mapped[list[float]] = mapped_column(Vector(EMBEDDING_DIMENSIONS))


class ExpenseReport(Base):
    __tablename__ = "expense_reports"

    id: Mapped[int] = mapped_column(primary_key=True)
    merchant_name: Mapped[str | None]
    receipt_date: Mapped[str | None]
    amount_original: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    currency: Mapped[str | None] = mapped_column(String(3))
    amount_usd: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    category: Mapped[str | None]
    status: Mapped[str]
    policy_citation: Mapped[str | None] = mapped_column(Text)
    suspected_prompt_injection: Mapped[bool] = mapped_column(default=False)
    reasoning: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
