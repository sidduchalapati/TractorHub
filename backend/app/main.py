from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.core.config import get_settings
from app.core.logging import logger
from app.schemas.common import HealthResponse
from app.api import (
    admin,
    auth,
    calculators,
    chat,
    community,
    dealers,
    equipment,
    listings,
    mechanics,
    notifications,
    ownership,
    profiles,
    tractors,
)

settings = get_settings()

app = FastAPI(
    title="TractorHub API",
    description="One Platform. Everything About Tractors. Backend REST API for India's tractor & agricultural marketplace.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error("Unhandled error on %s %s: %s", request.method, request.url.path, exc)
    return JSONResponse(
        status_code=500,
        content={"detail": "An internal server error occurred."},
    )


@app.get("/health", response_model=HealthResponse, tags=["System"])
async def health_check():
    return HealthResponse(
        status="ok",
        app_name=settings.APP_NAME,
        supabase_configured=settings.is_supabase_configured,
        environment=settings.APP_ENV,
    )


api_prefix = settings.API_V1_PREFIX
app.include_router(auth.router, prefix=api_prefix)
app.include_router(profiles.router, prefix=api_prefix)
app.include_router(tractors.router, prefix=api_prefix)
app.include_router(listings.router, prefix=api_prefix)
app.include_router(equipment.router, prefix=api_prefix)
app.include_router(dealers.router, prefix=api_prefix)
app.include_router(mechanics.router, prefix=api_prefix)
app.include_router(chat.router, prefix=api_prefix)
app.include_router(community.router, prefix=api_prefix)
app.include_router(ownership.router, prefix=api_prefix)
app.include_router(notifications.router, prefix=api_prefix)
app.include_router(calculators.router, prefix=api_prefix)
app.include_router(admin.router, prefix=api_prefix)
