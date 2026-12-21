from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ledgerlens.db.models import PolicyChunk


@dataclass(frozen=True)
class RetrievedChunk:
    section: str
    source_document: str
    content: str
    distance: float


class PolicyRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add_chunks(self, chunks: list[PolicyChunk]) -> None:
        self._session.add_all(chunks)

        await self._session.flush()

    async def search_similar(
        self, query_embedding: list[float], top_k: int = 3
    ) -> list[RetrievedChunk]:
        distance = PolicyChunk.embedding.cosine_distance(query_embedding).label(
            "distance"
        )

        stmt = select(PolicyChunk, distance).order_by(distance).limit(top_k)

        result = await self._session.execute(stmt)
        rows = result.all()

        return [
            RetrievedChunk(
                source_document=chunk.source_document,
                section=chunk.section,
                content=chunk.content,
                distance=float(dist),
            )
            for chunk, dist in rows
        ]
