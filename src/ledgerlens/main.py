from typing import Annotated

from fastapi import Depends, FastAPI

from ledgerlens.config import Settings, get_settings


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title=settings.app_name, debug=settings.debug)

    @app.get("/health")
    async def health(
        settings: Annotated[Settings, Depends(get_settings)],
    ) -> dict[str, str]:
        return {"status": "ok", "environment": settings.environment}

    return app


app = create_app()
