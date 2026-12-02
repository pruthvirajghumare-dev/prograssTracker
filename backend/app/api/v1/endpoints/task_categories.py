from fastapi import APIRouter


router = APIRouter(
    prefix="/task-categories",
    tags=["Task Categories"]
)