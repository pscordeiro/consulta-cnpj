"""
Health check endpoint
"""
from fastapi import APIRouter, HTTPException
from ...models.schemas import HealthResponse
from ...core.config import settings
from ...core.database import db_manager

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint

    Verifies API is running and database connection is working
    """
    db_status = "disconnected"

    try:
        # Test database connection
        conn = await db_manager.get_connection()
        await conn.fetchval("SELECT 1")
        await db_manager.release_connection(conn)
        db_status = "connected"
    except Exception as e:
        db_status = f"error: {str(e)}"

    return HealthResponse(
        status="ok" if db_status == "connected" else "degraded",
        database=db_status,
        version=settings.API_VERSION
    )
