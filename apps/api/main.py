"""
Nexora AI - FastAPI Main Application
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging

from app.core.config import settings
from app.api.v1.router import api_router
from app.db.session import engine
from app.db.base import Base

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting Nexora AI API")
    yield
    logger.info("Shutting down Nexora AI API")


app = FastAPI(
    title="Nexora AI API",
    description="Omnichannel AI Customer Service & Support Platform",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def widget_cors_middleware(request: Request, call_next):
    """
    The embeddable widget (/widget.js) is loaded from arbitrary third-party
    sites, so its API calls can't rely on the CORS_ORIGINS allowlist above.
    Widget endpoints are token-less and public by design, so a wide-open,
    credential-less CORS policy is safe to apply to them specifically.
    """
    is_widget_path = request.url.path.startswith("/api/v1/widget")

    if is_widget_path and request.method == "OPTIONS":
        response = JSONResponse(content={})
    else:
        response = await call_next(request)

    if is_widget_path:
        response.headers["Access-Control-Allow-Origin"] = "*"
        response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
        response.headers["Access-Control-Allow-Headers"] = "*"

    return response


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "An internal server error occurred."
            }
        },
    )


@app.get("/health")
async def health():
    return {"status": "healthy"}


@app.get("/ready")
async def ready():
    return {"status": "ready"}


app.include_router(api_router, prefix="/api/v1")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
