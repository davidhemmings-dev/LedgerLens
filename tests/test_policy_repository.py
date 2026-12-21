import os

import pytest
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine

from ledgerlens.config import EMBEDDING_DIMENSIONS
from ledgerlens.db.models import PolicyChunk
from ledgerlens.db.session import Base
from ledgerlens.rag.repository import PolicyRepository


@pytest.mark.integration
@pytest.mark.anyio
async def test_session_policy_repository() -> None:
    db_url = os.environ.get(
        "TEST_DATABASE_URL",
        "postgresql+psycopg://admin:admin@localhost:5432/ledgerlens_test",
    )
    engine = create_async_engine(db_url)
    try:
        async with engine.connect() as conn:
            trans = await conn.begin()
            await conn.run_sync(Base.metadata.create_all)
            async with AsyncSession(bind=conn) as session:
                repo = PolicyRepository(session=session)

                vec_meals = [1.0] + [0.0] * (EMBEDDING_DIMENSIONS - 1)
                vec_lodging = [0.0, 1.0] + [0.0] * (EMBEDDING_DIMENSIONS - 2)

                chunk_meals = PolicyChunk(
                    section="finance",
                    content="""El tope diario para comidas
                    en viajes de trabajo es de USD 50""",
                    embedding=vec_meals,
                    source_document="pdf",
                    chunk_index=1,
                )

                chunk_lodging = PolicyChunk(
                    section="Hotels",
                    content="""El alojamiento en hoteles requiere
                    aprobacion previa si supera USD 150""",
                    embedding=vec_lodging,
                    source_document="receipt",
                    chunk_index=2,
                )

                await repo.add_chunks([chunk_meals, chunk_lodging])
                results = await repo.search_similar(vec_meals, top_k=2)

                assert len(results) == 2
                assert results[0].section == chunk_meals.section
                assert results[0].source_document == chunk_meals.source_document
                assert results[0].distance < 0.01
                assert results[1].distance > 0.9

            await trans.rollback()

    finally:
        await engine.dispose()
