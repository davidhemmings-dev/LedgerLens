from typing import Protocol

from google import genai
from google.genai import errors, types
from langfuse import observe

from ledgerlens.config import EMBEDDING_DIMENSIONS


class EmbeddingError(Exception):
    pass


class TextEmbedder(Protocol):
    async def embed(self, text: str) -> list[float]: ...


class GeminiTextEmbedder:
    def __init__(
        self, api_key: str, model: str, dimensions: int = EMBEDDING_DIMENSIONS
    ) -> None:

        self._model = model
        self._dimensions = dimensions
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

    @observe(name="embed_query", as_type="generation")
    async def embed(self, text: str) -> list[float]:
        config = types.EmbedContentConfig(output_dimensionality=self._dimensions)
        try:
            response = await self._client.aio.models.embed_content(
                model=self._model, contents=text, config=config
            )

            if not response.embeddings:
                raise EmbeddingError("La api no devolvio embeddings")

            values = response.embeddings[0].values

            if not values:
                raise EmbeddingError("El embedding devuelto esta vacio")

            return values

        except errors.APIError as exc:
            raise EmbeddingError(f"mensaje: {exc.message}") from exc
