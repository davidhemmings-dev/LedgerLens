from unittest.mock import AsyncMock, MagicMock

import pytest
from google.genai import errors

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


@pytest.mark.anyio
async def test_429_model_1_fallback_model_2(monkeypatch: pytest.MonkeyPatch) -> None:
    extractor = GeminiReceiptExtractor(
        api_key="fake_key",
        model="gemini-3.5-flash",
        fallback_models=["gemini-3.5-flash-lite"],
    )
    error_429 = errors.APIError(429, {"error": {"message": "rate limit"}})
    expected = ReceiptExtraction(is_valid_receipt=True, reasoning="Fake reasoning")
    fake_response = MagicMock()
    fake_response.parsed = expected
    mock = AsyncMock(side_effect=[error_429, fake_response])
    monkeypatch.setattr(
        extractor._client.aio.models,
        "generate_content",
        mock,
    )

    result = await extractor.extract(b"fake", "image/pgn")

    assert result == expected
    assert result.is_valid_receipt
    assert mock.call_count == 2


@pytest.mark.anyio
async def test_401_model_1_extraction_error(monkeypatch: pytest.MonkeyPatch) -> None:
    extractor = GeminiReceiptExtractor(
        api_key="fake_key",
        model="gemini-3.5-flash",
        fallback_models=["gemini-3.5-flash-lite"],
    )
    error_401 = errors.APIError(401, {"error": {"message": "Unauthorize"}})

    mock = AsyncMock(side_effect=[error_401])
    monkeypatch.setattr(
        extractor._client.aio.models,
        "generate_content",
        mock,
    )

    with pytest.raises(ExtractionError):
        await extractor.extract(b"fake-pdf-bytest", "application/pdf")
    assert mock.call_count == 1


@pytest.mark.anyio
async def test_503_all_model_extraction_errors(monkeypatch: pytest.MonkeyPatch) -> None:
    fallback_models = ["model-1", "model-2", "model-3"]
    extractor = GeminiReceiptExtractor(
        api_key="fake_key",
        model="gemini-3.5-flash",
        fallback_models=fallback_models,
    )

    mock = AsyncMock(
        side_effect=errors.APIError(503, {"error": {"message": "Unauthorize"}})
    )
    monkeypatch.setattr(
        extractor._client.aio.models,
        "generate_content",
        mock,
    )

    with pytest.raises(ExtractionError):
        await extractor.extract(b"fake-pdf-bytest", "application/pdf")
    assert mock.call_count == 1 + len(fallback_models)
