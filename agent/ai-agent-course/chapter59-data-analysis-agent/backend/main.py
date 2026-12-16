from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.analysis import router as analysis_router
from app.api.routes.auth import router as auth_router
from app.core.config import get_settings

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "X-Demo-User"],
)

app.include_router(
    auth_router,
    prefix=settings.api_prefix,
)

app.include_router(
    analysis_router,
    prefix=settings.api_prefix,
)


@app.get("/health")
def health():
    return {
        "status": "ok",
        "app": settings.app_name,
    }