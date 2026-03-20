# LeveledLife Chronicle — FastAPI Application Entry Point
# Version: v0.2.0
#
# This is the main FastAPI app. It registers all routers (API endpoints)
# and configures middleware like CORS.

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.api.health import router as health_router

# Create the FastAPI application instance
app = FastAPI(
    title="LeveledLife Chronicle API",
    description="Gamified life OS backend — XP, leveling, journaling, and more.",
    version="0.2.0",
)

# ---- CORS Middleware ----
# Allow the React frontend (running on a different port) to call the API.
# In production, restrict origins to the actual frontend domain.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",   # React dev server
        "http://frontend:3000",    # Docker internal
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---- Register API Routers ----
# Each router handles a group of related endpoints
app.include_router(health_router)


@app.get("/")
def root() -> dict:
    """
    Root endpoint — returns a welcome message.
    Useful for quick verification that the API is running.
    """
    return {
        "message": "LeveledLife Chronicle API v0.2.0",
        "docs": "/docs",
        "health": "/health",
    }
