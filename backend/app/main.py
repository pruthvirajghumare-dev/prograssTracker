from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.db.dependencies import get_db
from app.api.v1.router import api_router
from app.core.config import settings

app = FastAPI(
    title="Progress Tracker API",
    description="Backend API for Progress Tracker Web and Android Applications",
    version="1.0.0"
)
app.include_router(
    api_router,
    prefix=settings.API_V1_PREFIX
)


@app.get("/")
def root():
    return {
        "success": True,
        "message": "Welcome to Progress Tracker API",
        "version": "1.0.0"
    }


@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=503,
            detail={
                "success": False,
                "status": "unhealthy",
                "database": "disconnected",
            },
        ) from exc

    return {
        "success": True,
        "status": "healthy",
        "database": "connected",
        "message": "Progress Tracker Backend is running"
    }