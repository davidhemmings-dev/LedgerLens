from decimal import Decimal

from ledgerlens.schemas.receipt import ExpenseCategory, ReceiptExtraction


def test_schema_receipt() -> None:
    receipt = ReceiptExtraction(
        is_valid_receipt=True,
        merchant_name="Factura dummy",
        total_amount=19.99,
        currency="USD",
        category=ExpenseCategory.MEALS,
        reasoning="Reasoning dummy",
    )

    assert receipt.total_amount_decimal == Decimal("19.99")
