from unittest.mock import AsyncMock, MagicMock

import pytest

from ledgerlens.llm.extractor import ExtractionError, GeminiReceiptExtractor
from ledgerlens.schemas.receipt import ReceiptExtraction


@pytest.mark.anyio
async def test_extract_returns_receipt(monkeypatch: pytest.MonkeyPatch) -> None:
    extractor = GeminiReceiptExtractor(api_key="fake-key", model="gemini-3.5-flash")
    expected = ReceiptExtraction(is_valid_receipt=True, reasoning="Fake reasoning")
    fake_response = MagicMock()
    fake_response.parsed = expected
    monkeypatch.setattr(
        extractor._client.aio.models,
        "generate_content",
        AsyncMock(return_value=fake_response),
    )

    result = await extractor.extract(b"fake-pdf-bytes", "application/pdf")

    assert result == expected


@pytest.mark.anyio
async def test_extract_raises_on_empty_output(monkeypatch: pytest.MonkeyPatch) -> None:

    extractor = GeminiReceiptExtractor(api_key="fake-key", model="gemini-3.5-flash")

    fake_response = MagicMock()

    monkeypatch.setattr(
        extractor._client.aio.models,
        "generate_content",
        AsyncMock(return_value=fake_response),
    )

    with pytest.raises(ExtractionError):
        await extractor.extract(b"fake-pdf-bytest", "application/pdf")
