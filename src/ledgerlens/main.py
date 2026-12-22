from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse

from ledgerlens.api.routes import router as audits_router
from ledgerlens.config import Settings, get_settings
from ledgerlens.db.session import engine
from ledgerlens.llm.embeddings import EmbeddingError
from ledgerlens.llm.extractor import ExtractionError


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    yield
    await engine.dispose()


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(lifespan=lifespan, title=settings.app_name, debug=settings.debug)
    app.include_router(router=audits_router)

    @app.get("/health")
    async def health(
        settings: Annotated[Settings, Depends(get_settings)],
    ) -> dict[str, str]:
        return {"status": "ok", "environment": settings.environment}

    @app.exception_handler(ExtractionError)
    async def extraction_exception_handler(_: Request, exc: Exception) -> JSONResponse:
        return JSONResponse(status_code=502, content={"detail": str(exc)})

    @app.exception_handler(EmbeddingError)
    async def emebdding_exception_handler(_: Request, exc: Exception) -> JSONResponse:
        return JSONResponse(status_code=502, content={"detail": str(exc)})

    return app


app = create_app()
