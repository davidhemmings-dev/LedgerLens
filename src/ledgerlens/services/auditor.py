from decimal import Decimal

from langfuse import observe
from sqlalchemy.ext.asyncio import AsyncSession

from ledgerlens.llm.embeddings import TextEmbedder
from ledgerlens.llm.extractor import ReceiptExtractor
from ledgerlens.rag.repository import PolicyRepository
from ledgerlens.schemas.audit import AuditResult, AuditStatus
from ledgerlens.schemas.receipt import ReceiptExtraction
from ledgerlens.services.tools import convertir_moneda_usd, registrar_rendicion


class ExpenseAuditor:
    def __init__(
        self,
        extractor: ReceiptExtractor,
        embedder: TextEmbedder,
        policy_repo: PolicyRepository,
        session: AsyncSession,
        max_auto_approve_usd: Decimal,
    ) -> None:
        self._extractor = extractor
        self._embedder = embedder
        self._policy_repo = policy_repo
        self._session = session
        self._max_auto_approve_usd = max_auto_approve_usd

    async def _finalize(
        self,
        extraction: ReceiptExtraction,
        status: AuditStatus,
        amount_usd: Decimal | None,
        policy_citation: str | None,
        reasoning: str,
    ) -> AuditResult:
        report = await registrar_rendicion(
            self._session, extraction, status, amount_usd, policy_citation, reasoning
        )

        result = AuditResult(
            policy_citation=report.policy_citation,
            status=status,
            amount_original=report.amount_original,
            amount_usd=report.amount_usd,
            currency=report.currency,
            reasoning=report.reasoning,
            report_id=report.id,
            suspected_prompt_injection=report.suspected_prompt_injection,
        )

        return result

    @observe(name="audit_receipt")
    async def audit_receipt(self, file_bytes: bytes, mime_type: str) -> AuditResult:
        extraction = await self._extractor.extract(
            file_bytes=file_bytes, mime_type=mime_type
        )
        if extraction.suspected_prompt_injection:
            return await self._finalize(
                extraction=extraction,
                status=AuditStatus.PENDING_HUMAN_REVIEW,
                reasoning=extraction.reasoning,
                policy_citation=None,
                amount_usd=None,
            )
        if not extraction.is_valid_receipt:
            return await self._finalize(
                extraction=extraction,
                status=AuditStatus.REJECTED,
                reasoning=extraction.reasoning,
                policy_citation=None,
                amount_usd=None,
            )
        if extraction.total_amount_decimal is None or extraction.currency is None:
            return await self._finalize(
                extraction=extraction,
                status=AuditStatus.PENDING_HUMAN_REVIEW,
                amount_usd=None,
                policy_citation=None,
                reasoning=extraction.reasoning,
            )

        try:
            amount_usd = convertir_moneda_usd(
                extraction.total_amount_decimal, extraction.currency
            )

        except ValueError as exc:
            return await self._finalize(
                extraction=extraction,
                status=AuditStatus.PENDING_HUMAN_REVIEW,
                amount_usd=None,
                policy_citation=None,
                reasoning=str(exc),
            )

        category = extraction.category.value if extraction.category else "general"
        query_text = f"Expense policy for category {category} amount {amount_usd} USD"

        query_vec = await self._embedder.embed(query_text)

        chunks = await self._policy_repo.search_similar(query_vec, top_k=3)

        policy_citation = (
            f"{chunks[0].source_document} - {chunks[0].section}" if chunks else None
        )

        if not chunks:
            return await self._finalize(
                extraction=extraction,
                status=AuditStatus.PENDING_HUMAN_REVIEW,
                amount_usd=amount_usd,
                policy_citation=policy_citation,
                reasoning="No matching expense policy found; requires human review",
            )

        if amount_usd > self._max_auto_approve_usd:
            return await self._finalize(
                extraction=extraction,
                status=AuditStatus.PENDING_HUMAN_REVIEW,
                amount_usd=amount_usd,
                policy_citation=policy_citation,
                reasoning=(
                    f"Amount {amount_usd} USD exceeds auto-approve"
                    f"limit of {self._max_auto_approve_usd} USD"
                ),
            )

        return await self._finalize(
            extraction=extraction,
            status=AuditStatus.APPROVED,
            amount_usd=amount_usd,
            policy_citation=policy_citation,
            reasoning=f"Approved under {policy_citation}. {extraction.reasoning}",
        )
