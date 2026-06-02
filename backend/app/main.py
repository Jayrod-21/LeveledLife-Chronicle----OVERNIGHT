# LeveledLife Chronicle — FastAPI Application Entry Point
# Version: v1.0.0
#
# This is the main FastAPI app. It registers all routers (API endpoints)
# and configures middleware like CORS.

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from app.core.config import settings
from app.api.health import router as health_router
from app.api.gamification import router as gamification_router
from app.api.journal import router as journal_router
from app.api.avatar import router as avatar_router
from app.api.office import router as office_router
from app.api.skill_trees import router as skill_trees_router
from app.api.auth import router as auth_router
from app.api.data_export import router as data_export_router

# Create the FastAPI application instance
app = FastAPI(
    title="LeveledLife Chronicle API",
    description="Gamified life OS backend — XP, leveling, journaling, and more.",
    version="1.0.0",
)

# ---- CORS Middleware ----
# Allow the React frontend (running on a different port) to call the API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",   # React dev server (default)
        "http://localhost:3001",   # React dev server (custom port)
        "http://frontend:3000",    # Docker internal
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---- Static Files (for uploaded audio) ----
uploads_dir = Path("/app/uploads")
uploads_dir.mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=str(uploads_dir)), name="uploads")

# ---- Register API Routers ----
app.include_router(health_router)
app.include_router(gamification_router)
app.include_router(journal_router)
app.include_router(avatar_router)
app.include_router(office_router)
app.include_router(skill_trees_router)
app.include_router(auth_router)
app.include_router(data_export_router)


@app.get("/")
def root() -> dict:
    """Root endpoint — returns API info."""
    return {
        "message": "LeveledLife Chronicle API v1.0.0",
        "docs": "/docs",
        "health": "/health",
    }
