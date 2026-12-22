from decimal import Decimal
from unittest.mock import AsyncMock, MagicMock

import pytest

from ledgerlens.rag.repository import RetrievedChunk
from ledgerlens.schemas.audit import AuditStatus
from ledgerlens.schemas.receipt import ExpenseCategory, ReceiptExtraction
from ledgerlens.services.auditor import ExpenseAuditor


def _build_auditor(
    extraction: ReceiptExtraction, chunks: list[RetrievedChunk]
) -> tuple[ExpenseAuditor, AsyncMock]:
    extractor = AsyncMock()
    extractor.extract.return_value = extraction
    embedder = AsyncMock()
    embedder.embed.return_value = [0.1, 0.2, 0.3]
    policy_repo = AsyncMock()
    policy_repo.search_similar.return_value = chunks
    session = MagicMock()
    session.flush = AsyncMock()
    auditor = ExpenseAuditor(
        extractor=extractor,
        embedder=embedder,
        policy_repo=policy_repo,
        session=session,
        max_auto_approve_usd=Decimal("500.00"),
    )
    return (auditor, embedder)


@pytest.mark.parametrize(
    ("extraction"),
    [
        (
            ReceiptExtraction(
                category=None,
                currency=None,
                merchant_name=None,
                suspected_prompt_injection=True,
                is_valid_receipt=False,
                total_amount=None,
                receipt_date=None,
                reasoning="Posible prompt injection",
            )
        ),
        (
            ReceiptExtraction(
                category=None,
                currency=None,
                merchant_name=None,
                suspected_prompt_injection=False,
                is_valid_receipt=True,
                total_amount=None,
                receipt_date=None,
                reasoning="Posible prompt injection",
            )
        ),
        (
            ReceiptExtraction(
                category=None,
                currency=None,
                merchant_name=None,
                suspected_prompt_injection=False,
                is_valid_receipt=True,
                total_amount=10.00,
                receipt_date=None,
                reasoning="Posible prompt injection",
            )
        ),
        (
            ReceiptExtraction(
                category=None,
                currency="USD",
                merchant_name=None,
                suspected_prompt_injection=False,
                is_valid_receipt=True,
                total_amount=None,
                receipt_date=None,
                reasoning="Posible prompt injection",
            )
        ),
    ],
)
@pytest.mark.anyio
async def test_auditor_pending_human(extraction: ReceiptExtraction) -> None:

    auditor, embedder = _build_auditor(extraction=extraction, chunks=[])

    result = await auditor.audit_receipt(b"bytes", "application/pdf")

    assert result.status == AuditStatus.PENDING_HUMAN_REVIEW


@pytest.mark.anyio
async def test_auditor_rejected() -> None:
    extraction = ReceiptExtraction(
        category=None,
        currency="USD",
        merchant_name=None,
        suspected_prompt_injection=False,
        is_valid_receipt=False,
        total_amount=None,
        receipt_date=None,
        reasoning="Posible prompt injection",
    )

    auditor, embedder = _build_auditor(extraction=extraction, chunks=[])

    result = await auditor.audit_receipt(b"bytes", "application/pdf")

    assert result.status == AuditStatus.REJECTED


@pytest.mark.anyio
async def test_auditor_accept() -> None:
    extraction = ReceiptExtraction(
        category=ExpenseCategory.SOFTWARE,
        currency="USD",
        merchant_name="merchant dummy",
        suspected_prompt_injection=False,
        is_valid_receipt=True,
        total_amount=200.00,
        receipt_date="2026-09-10",
        reasoning="Posible prompt injection",
    )

    auditor, embedder = _build_auditor(
        extraction=extraction,
        chunks=[
            RetrievedChunk(
                content="content",
                distance=1.0,
                section="Section",
                source_document="Source document",
            )
        ],
    )

    result = await auditor.audit_receipt(b"bytes", "application/pdf")

    assert result.status == AuditStatus.APPROVED
