from unittest.mock import AsyncMock, MagicMock

import pytest

from ledgerlens.config import EMBEDDING_DIMENSIONS
from ledgerlens.llm.embeddings import EmbeddingError, GeminiTextEmbedder


@pytest.fixture
def embedder() -> GeminiTextEmbedder:
    return GeminiTextEmbedder(
        api_key="fake_key",
        model="gemini-embedding-001",
        dimensions=EMBEDDING_DIMENSIONS,
    )


@pytest.mark.anyio
async def test_embed_text(
    monkeypatch: pytest.MonkeyPatch, embedder: GeminiTextEmbedder
) -> None:
    expected: list[float] = [12.00, 13.00]
    fake_response = MagicMock()
    fake_response.embeddings[0].values = expected

    monkeypatch.setattr(
        embedder._client.aio.models,
        "embed_content",
        AsyncMock(return_value=fake_response),
    )

    result = await embedder.embed("Text example")

    assert result == expected


@pytest.mark.anyio
async def test_embed_not_embeddings(
    monkeypatch: pytest.MonkeyPatch, embedder: GeminiTextEmbedder
) -> None:

    fake_response = MagicMock()
    fake_response.embeddings = None

    monkeypatch.setattr(
        embedder._client.aio.models,
        "embed_content",
        AsyncMock(return_value=fake_response),
    )
    with pytest.raises(EmbeddingError):
        await embedder.embed("Example text")


@pytest.mark.anyio
async def test_embed_not_values(
    monkeypatch: pytest.MonkeyPatch, embedder: GeminiTextEmbedder
) -> None:
    embedder = GeminiTextEmbedder(
        api_key="fake_key",
        model="gemini-embedding-001",
        dimensions=EMBEDDING_DIMENSIONS,
    )

    fake_response = MagicMock()
    fake_response.embeddings[0].values = None

    monkeypatch.setattr(
        embedder._client.aio.models,
        "embed_content",
        AsyncMock(return_value=fake_response),
    )
    with pytest.raises(EmbeddingError):
        await embedder.embed("Example text")
