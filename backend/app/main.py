from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from app.core.config import settings
from app.api.v1 import api_router

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="REST API для Дворца школьников Digital Urpaq",
    openapi_url="/api/v1/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc",
    redirect_slashes=False,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")

# Основной префикс /api/v1 (через nginx/proxy)
app.include_router(api_router, prefix="/api/v1")

# Запасной префикс /v1 (прямые запросы без proxy)
app.include_router(api_router, prefix="/v1")


@app.get("/")
async def root():
    return {"message": "Digital Urpaq API", "version": settings.VERSION, "docs": "/docs"}


@app.get("/health")
async def health():
    return {"status": "ok"}
