from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.db.dependencies import get_db
from app.schemas.task_recurrence import (
    TaskRecurrenceCreateRequest,
    TaskRecurrenceResponse,
)
from app.services.task_recurrence_service import (
    create_task_recurrence,
    deactivate_task_recurrence,
    get_task_recurrence,
)


router = APIRouter(prefix="/tasks", tags=["Task Recurrences"])


def _raise_recurrence_error(exc):
    if isinstance(exc, LookupError):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    if isinstance(exc, ValueError):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    if isinstance(exc, SQLAlchemyError):
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Task recurrence operation failed.",
        ) from exc

    raise exc


@router.post(
    "/{task_id}/recurrence",
    response_model=TaskRecurrenceResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_task_recurrence(
    task_id: int,
    payload: TaskRecurrenceCreateRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    try:
        return create_task_recurrence(
            db,
            task_id,
            current_user.user_id,
            payload.model_dump(),
        )
    except (LookupError, ValueError, SQLAlchemyError) as exc:
        _raise_recurrence_error(exc)


@router.get(
    "/{task_id}/recurrence",
    response_model=TaskRecurrenceResponse,
)
def retrieve_task_recurrence(
    task_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    try:
        return get_task_recurrence(db, task_id, current_user.user_id)
    except (LookupError, SQLAlchemyError) as exc:
        _raise_recurrence_error(exc)


@router.patch(
    "/recurrences/{recurrence_id}/deactivate",
    response_model=TaskRecurrenceResponse,
)
def deactivate_recurrence(
    recurrence_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    try:
        return deactivate_task_recurrence(
            db,
            recurrence_id,
            current_user.user_id,
        )
    except (LookupError, SQLAlchemyError) as exc:
        _raise_recurrence_error(exc)
