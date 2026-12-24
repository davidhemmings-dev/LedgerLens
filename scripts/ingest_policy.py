import asyncio
from pathlib import Path

from sqlalchemy import delete

from ledgerlens.config import EMBEDDING_DIMENSIONS, get_settings
from ledgerlens.db.models import PolicyChunk
from ledgerlens.db.session import AsyncSessionLocal
from ledgerlens.llm.embeddings import GeminiTextEmbedder
from ledgerlens.rag.chunking import chunk_text
from ledgerlens.rag.repository import PolicyRepository

POLICY_PATH = Path("data/expense_policy.md")


def parse_markdown_sections(text: str) -> list[tuple[str, str]]:
    """Split a markdown policy document into (section_title, body) pairs."""
    sections: list[tuple[str, str]] = []
    current_title: str | None = None
    buffer: list[str] = []

    for line in text.splitlines():
        if line.startswith("## "):
            if current_title is not None:
                body = "\n".join(buffer).strip()
                if body:
                    sections.append((current_title, body))
            current_title = line.removeprefix("## ").strip()
            buffer = []
        elif current_title is not None:
            buffer.append(line)

    if current_title is not None:
        body = "\n".join(buffer).strip()
        if body:
            sections.append((current_title, body))

    return sections


async def ingest_policy(policy_path: Path = POLICY_PATH) -> int:
    settings = get_settings()
    embedder = GeminiTextEmbedder(
        api_key=settings.llm_api_key.get_secret_value(),
        model=settings.gemini_embedding_model,
        dimensions=EMBEDDING_DIMENSIONS,
    )

    sections = parse_markdown_sections(policy_path.read_text(encoding="utf-8"))
    source_document = policy_path.name
    chunks_to_insert: list[PolicyChunk] = []
    chunk_index = 0

    for section_title, body in sections:
        for part in chunk_text(body, chunk_size=500, overlap=100):
            embedding = await embedder.embed(f"{section_title}\n{part}")
            chunks_to_insert.append(
                PolicyChunk(
                    source_document=source_document,
                    section=section_title,
                    chunk_index=chunk_index,
                    content=part,
                    embedding=embedding,
                )
            )
            chunk_index += 1

    async with AsyncSessionLocal() as session:
        repo = PolicyRepository(session=session)
        # Re-ingesting the same policy replaces old chunks (idempotent).
        await session.execute(
            delete(PolicyChunk).where(PolicyChunk.source_document == source_document)
        )
        await repo.add_chunks(chunks_to_insert)
        await session.commit()

    return len(chunks_to_insert)


async def main() -> None:
    count = await ingest_policy()
    print(f"Ingested {count} policy chunks from {POLICY_PATH.name}.")


if __name__ == "__main__":
    asyncio.run(main())
