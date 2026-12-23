from json import loads
from logging import makeLogRecord

import pytest

from ledgerlens.logging_config import JsonLogFormatter, redact_pii


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("4532-1234-5432-1562", "[REDACTED_CARD]"),
        ("cliente@empresa.com", "[REDACTED_EMAIL]"),
        ("Receipt approved for 120.50 USD", "Receipt approved for 120.50 USD"),
        (
            "El cliente: 4532-1234-5432-1562 fue aprobado",
            "El cliente: [REDACTED_CARD] fue aprobado",
        ),
    ],
)
def test_redacted_pii(text: str, expected: str) -> None:
    result = redact_pii(text=text)

    assert result == expected


def test_json_log_formatter() -> None:
    record = makeLogRecord(
        {"name": "ledgerlens", "levelname": "INFO", "msg": "card 4532-1234-5678-9010"}
    )

    result = JsonLogFormatter().format(record=record)
    data = loads(result)

    assert data["level"] == "INFO"
    assert "4532-1234-5678-9010" not in data["message"]
    assert data["message"] == "card [REDACTED_CARD]"
