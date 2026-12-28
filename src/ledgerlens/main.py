from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from logging import getLogger
from typing import Annotated

from fastapi import Depends, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from langfuse import get_client

from ledgerlens.api.routes import router as audits_router
from ledgerlens.config import Settings, get_settings
from ledgerlens.db.session import engine
from ledgerlens.llm.embeddings import EmbeddingError
from ledgerlens.llm.extractor import ExtractionError
from ledgerlens.logging_config import configure_logging

logger = getLogger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    yield
    get_client().flush()
    await engine.dispose()


def create_app() -> FastAPI:
    configure_logging()
    settings = get_settings()
    app = FastAPI(lifespan=lifespan, title=settings.app_name, debug=settings.debug)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_methods=["GET", "POST", "PATCH"],
        allow_headers=["*"],
    )
    app.include_router(router=audits_router)

    @app.get("/health")
    async def health(
        settings: Annotated[Settings, Depends(get_settings)],
    ) -> dict[str, str]:
        return {"status": "ok", "environment": settings.environment}

    @app.exception_handler(ExtractionError)
    async def extraction_exception_handler(_: Request, exc: Exception) -> JSONResponse:
        logger.error("Eexption error extractin error")
        return JSONResponse(status_code=502, content={"detail": str(exc)})

    @app.exception_handler(EmbeddingError)
    async def emebdding_exception_handler(_: Request, exc: Exception) -> JSONResponse:
        logger.error("Execption error emebddingError")
        return JSONResponse(status_code=502, content={"detail": str(exc)})

    return app


app = create_app()
