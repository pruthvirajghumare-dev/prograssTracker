from fastapi import APIRouter


router = APIRouter(
    prefix="/focus",
    tags=["Focus Sessions"]
)