from typing import Protocol

from google import genai
from google.genai import errors, types
from langfuse import observe

from ledgerlens.config import FALLBACK_STATUS_CODES
from ledgerlens.llm.prompts import RECEIPT_EXTRACTION_SYSTEM_PROMPT
from ledgerlens.schemas.receipt import ReceiptExtraction


class ExtractionError(Exception):
    pass


class ReceiptExtractor(Protocol):
    async def extract(self, file_bytes: bytes, mime_type: str) -> ReceiptExtraction: ...


class GeminiReceiptExtractor:
    def __init__(
        self, api_key: str, model: str, fallback_models: list[str] | None = None
    ) -> None:
        self._model = model
        self._models = list(dict.fromkeys([model, *(fallback_models or [])]))
        self._client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(
                timeout=30_000,
                retry_options=types.HttpRetryOptions(
                    attempts=3,
                    initial_delay=1.0,
                    exp_base=2.0,
                    http_status_codes=[429, 500, 502, 503, 504],
                ),
            ),
        )

    @observe(name="extract_receip", as_type="generation", capture_input=False)
    async def extract(self, file_bytes: bytes, mime_type: str) -> ReceiptExtraction:
        content_config = types.GenerateContentConfig(
            system_instruction=RECEIPT_EXTRACTION_SYSTEM_PROMPT,
            temperature=0.0,
            response_mime_type="application/json",
            response_schema=ReceiptExtraction,
        )

        last_error: errors.APIError | None = None
        part = types.Part.from_bytes(data=file_bytes, mime_type=mime_type)
        for model in self._models:
            try:
                response = await self._client.aio.models.generate_content(
                    model=model,
                    contents=[part, "Extract the receipt data."],
                    config=content_config,
                )
                if not isinstance(response.parsed, ReceiptExtraction):
                    raise ExtractionError("Invalid or empty structured output")
                return response.parsed
            except errors.APIError as exc:
                if exc.code not in FALLBACK_STATUS_CODES:
                    raise ExtractionError(f"Gemini API error: {exc.message}") from exc
                last_error = exc
        raise ExtractionError(
            f"All gemini models failed{last_error.message if last_error else 'unknown'}"
        ) from last_error
