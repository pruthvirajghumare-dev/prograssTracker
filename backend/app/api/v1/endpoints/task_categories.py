
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.db.dependencies import get_db
from app.models.user import User
from app.schemas.task_category import (
    TaskCategoryCreateRequest,
    TaskCategoryUpdateRequest,
    TaskCategoryResponse,
)
from app.services.task_category_crud_service import (
    get_categories,
    create_category,
    update_category,
    delete_category,
)


router = APIRouter(
    prefix="/task-categories",
    tags=["Task Categories"],
)


@router.get(
    "/",
    response_model=list[TaskCategoryResponse],
)
def list_task_categories(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        return get_categories(db, current_user.user_id)
    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Categories could not be retrieved.",
        ) from exc


@router.post(
    "/",
    response_model=TaskCategoryResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_task_category(
    data: TaskCategoryCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        return create_category(db, current_user.user_id, data)

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc

    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Category creation could not be completed.",
        ) from exc


@router.patch(
    "/{category_id}",
    response_model=TaskCategoryResponse,
)
def edit_task_category(
    category_id: int,
    data: TaskCategoryUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        return update_category(
            db,
            current_user.user_id,
            category_id,
            data,
        )

    except LookupError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc

    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Category update could not be completed.",
        ) from exc


@router.delete(
    "/{category_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_task_category(
    category_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        delete_category(db, current_user.user_id, category_id)
        return None

    except LookupError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Category deletion could not be completed.",
        ) from exc
