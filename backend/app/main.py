"""
Main FastAPI application
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from .core.config import settings
from .core.database import db_manager
from .api.endpoints import cnpj, health


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan events for the application
    """
    # Startup: Initialize database connection pool
    await db_manager.connect()
    print("✓ Database connection pool initialized")

    yield

    # Shutdown: Close database connection pool
    await db_manager.disconnect()
    print("✓ Database connection pool closed")


# Create FastAPI application
app = FastAPI(
    title=settings.API_TITLE,
    version=settings.API_VERSION,
    description=settings.API_DESCRIPTION,
    lifespan=lifespan,
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router)
app.include_router(cnpj.router, prefix="/api")


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "CNPJ Receita Federal API",
        "version": settings.API_VERSION,
        "docs": "/docs",
        "health": "/health"
    }
