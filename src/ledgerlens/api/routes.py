from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ledgerlens.config import EMBEDDING_DIMENSIONS, Settings, get_settings
from ledgerlens.db.models import ExpenseReport
from ledgerlens.db.session import get_db_session
from ledgerlens.llm.embeddings import GeminiTextEmbedder
from ledgerlens.llm.extractor import GeminiReceiptExtractor
from ledgerlens.rag.repository import PolicyRepository
from ledgerlens.schemas.audit import AuditResult, AuditReviewRequest, AuditStatus
from ledgerlens.services.auditor import ExpenseAuditor

ALLOWED_MIME_TYPES = ["application/pdf", "image/jpeg", "image/png"]
MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024


router = APIRouter(prefix="/audits", tags=["audits"])


def get_auditor(
    session: Annotated[AsyncSession, Depends(get_db_session)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> ExpenseAuditor:
    repository = PolicyRepository(session=session)
    extractor = GeminiReceiptExtractor(
        api_key=settings.llm_api_key.get_secret_value(),
        model=settings.gemini_model,
        fallback_models=settings.gemini_models,
    )
    embedder = GeminiTextEmbedder(
        api_key=settings.llm_api_key.get_secret_value(),
        model=settings.gemini_embedding_model,
        dimensions=EMBEDDING_DIMENSIONS,
    )

    return ExpenseAuditor(
        extractor=extractor,
        embedder=embedder,
        policy_repo=repository,
        session=session,
        max_auto_approve_usd=Decimal(str(settings.max_auto_approve_usd)),
    )


@router.post("", status_code=201, response_model=AuditResult)
async def upload_audit_file(
    file: UploadFile,
    auditor: Annotated[ExpenseAuditor, Depends(get_auditor)],
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> AuditResult:
    if file.content_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(415, "Content-type not support")

    content = await file.read()
    if not content:
        raise HTTPException(400, "the file is empty")
    if len(content) > MAX_FILE_SIZE_BYTES:
        raise HTTPException(413, "File greater than 10 mb")

    result = await auditor.audit_receipt(content, file.content_type)
    await session.commit()

    return result


@router.get("", status_code=200, response_model=list[AuditResult])
async def get_audits(
    session: Annotated[AsyncSession, Depends(get_db_session)],
    status: AuditStatus | None = None,
) -> list[AuditResult]:

    stmt = select(ExpenseReport).order_by(ExpenseReport.created_at.desc()).limit(50)
    if status is not None:
        stmt = stmt.where(ExpenseReport.status == status.value)

    result = await session.execute(stmt)
    reports = result.scalars().all()

    list_reports = [
        AuditResult(
            report_id=report.id,
            currency=report.currency,
            status=AuditStatus(report.status),
            suspected_prompt_injection=report.suspected_prompt_injection,
            amount_usd=report.amount_usd,
            amount_original=report.amount_original,
            policy_citation=report.policy_citation,
            reasoning=report.reasoning,
        )
        for report in reports
    ]

    return list_reports


@router.patch("/{report_id}", response_model=AuditResult)
async def review_audit(
    session: Annotated[AsyncSession, Depends(get_db_session)],
    report_id: int,
    payload: AuditReviewRequest,
) -> AuditResult:
    report = await session.get(ExpenseReport, report_id)
    if report is None:
        raise HTTPException(status_code=404, detail="Audit report not found")

    if report.status != AuditStatus.PENDING_HUMAN_REVIEW:
        raise HTTPException(
            status_code=409, detail="Audit status is not pending human review"
        )
    report.status = payload.status.value

    if payload.note and payload.note.strip():
        report.reasoning = f"{report.reasoning} | Human review: {payload.note.strip()}"

    await session.commit()

    return AuditResult(
        report_id=report.id,
        currency=report.currency,
        status=AuditStatus(report.status),
        suspected_prompt_injection=report.suspected_prompt_injection,
        amount_usd=report.amount_usd,
        amount_original=report.amount_original,
        policy_citation=report.policy_citation,
        reasoning=report.reasoning,
    )
