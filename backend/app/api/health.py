# LeveledLife Chronicle — Health Check Endpoint
# Version: v0.2.0
#
# Provides a /health endpoint for Docker health checks and monitoring.
# Verifies both the API server and database connection are working.

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.database import get_db

# Create a router for health-related endpoints
router = APIRouter(tags=["health"])


@router.get("/health")
def health_check(db: Session = Depends(get_db)) -> dict:
    """
    Health check endpoint that verifies:
    1. The FastAPI server is running and responding
    2. The PostgreSQL database connection is alive

    Returns:
        dict with status "healthy" and database connection status.
        If the DB is unreachable, returns status "degraded".
    """
    # Try to execute a simple query to verify DB connectivity
    try:
        db.execute(text("SELECT 1"))
        db_status = "connected"
    except Exception as e:
        db_status = f"error: {str(e)}"

    return {
        "status": "healthy" if db_status == "connected" else "degraded",
        "service": "LeveledLife Chronicle API",
        "version": "0.2.0",
        "database": db_status,
    }
