from typing import Protocol

from google import genai
from google.genai import errors, types

from ledgerlens.llm.prompts import RECEIPT_EXTRACTION_SYSTEM_PROMPT
from ledgerlens.schemas.receipt import ReceiptExtraction


class ExtractionError(Exception):
    pass


class ReceiptExtractor(Protocol):
    async def extract(self, file_bytes: bytes, mime_type: str) -> ReceiptExtraction: ...


class GeminiReceiptExtractor:
    def __init__(self, api_key: str, model: str) -> None:
        self._model = model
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

    async def extract(self, file_bytes: bytes, mime_type: str) -> ReceiptExtraction:
        content_config = types.GenerateContentConfig(
            system_instruction=RECEIPT_EXTRACTION_SYSTEM_PROMPT,
            temperature=0.0,
            response_mime_type="application/json",
            response_schema=ReceiptExtraction,
        )

        try:
            part = types.Part.from_bytes(data=file_bytes, mime_type=mime_type)

            response = await self._client.aio.models.generate_content(
                model=self._model,
                contents=[part, "Extract the receipt data."],
                config=content_config,
            )

            if not isinstance(response.parsed, ReceiptExtraction):
                raise ExtractionError("Invalid or empty structured output")

            return response.parsed
        except errors.APIError as exc:
            raise ExtractionError(f"Gemini API error: {exc.message}") from exc
