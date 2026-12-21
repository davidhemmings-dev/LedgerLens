from decimal import Decimal

import pytest

from ledgerlens.services.tools import convertir_moneda_usd


@pytest.mark.parametrize(
    ("monto", "moneda"),
    [
        # Montos invalidos
        (Decimal("-02.20"), "EUR"),
        (10, "EUR"),
        # Moneda errornea
        (Decimal("50.50"), "PESO"),
        (Decimal("05.20"), "DOLAR"),
    ],
)
def test_convertir_moneda_raises(monto: Decimal, moneda: str) -> None:
    with pytest.raises(ValueError):
        convertir_moneda_usd(monto, moneda)


@pytest.mark.parametrize(
    ("monto", "moneda", "esperado"),
    [
        # Normalizacion
        (Decimal("10.00"), " USD ", Decimal("10.00")),
        (Decimal("3200.00"), "ars", Decimal("3.20")),
        # # montos validos
        (Decimal("100.00"), "EUR", Decimal("108.00")),
    ],
)
def test_convertir_moneda(monto: Decimal, moneda: str, esperado: Decimal) -> None:
    assert convertir_moneda_usd(monto, moneda) == esperado
