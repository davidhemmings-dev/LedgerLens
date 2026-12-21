from decimal import ROUND_HALF_UP, Decimal
from typing import Final

from sqlalchemy.ext.asyncio import AsyncSession

from ledgerlens.db.models import ExpenseReport
from ledgerlens.schemas.audit import AuditStatus
from ledgerlens.schemas.receipt import ReceiptExtraction

EXCHANGE_RATES_TO_USD: Final[dict[str, Decimal]] = {
    "USD": Decimal("1.0"),
    "EUR": Decimal("1.08"),
    "ARS": Decimal("0.001"),
    "BRL": Decimal("0.18"),
}


def convertir_moneda_usd(monto: Decimal, moneda: str) -> Decimal:

    if not isinstance(monto, Decimal):
        raise ValueError("Amount is not decimal")

    if monto < Decimal("0.00"):
        raise ValueError("Amount cannot be negative")

    code = moneda.strip().upper()

    if code not in EXCHANGE_RATES_TO_USD:
        raise ValueError(f"Unsupported currency: {code}")

    conversion = (monto * EXCHANGE_RATES_TO_USD[code]).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )

    return conversion


async def registrar_rendicion(
    session: AsyncSession,
    extraction: ReceiptExtraction,
    status: AuditStatus,
    amount_usd: Decimal | None,
    policy_citation: str | None,
    reasoning: str,
) -> ExpenseReport:
    report = ExpenseReport(
        amount_original=extraction.total_amount_decimal,
        category=extraction.category.value if extraction.category else None,
        status=status.value,
        suspected_prompt_injection=extraction.suspected_prompt_injection,
        merchant_name=extraction.merchant_name,
        receipt_date=extraction.receipt_date,
        currency=extraction.currency,
        amount_usd=amount_usd,
        policy_citation=policy_citation,
        reasoning=reasoning,
    )

    session.add(report)
    await session.flush()

    return report
