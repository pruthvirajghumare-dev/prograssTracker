
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.models.task_category import TaskCategory


def get_categories(db, user_id: int):
    return db.execute(
        select(TaskCategory)
        .where(TaskCategory.user_id == user_id)
        .order_by(TaskCategory.category_id.asc())
    ).scalars().all()


def create_category(db, user_id: int, data):
    category = TaskCategory(
        user_id=user_id,
        category_name=data.category_name,
        color_code=data.color_code,
    )

    try:
        db.add(category)
        db.commit()
        db.refresh(category)
        return category

    except IntegrityError as exc:
        db.rollback()
        raise ValueError(
            "A category with this name already exists."
        ) from exc

    except SQLAlchemyError:
        db.rollback()
        raise


def update_category(db, user_id: int, category_id: int, data):
    category = db.execute(
        select(TaskCategory).where(
            TaskCategory.category_id == category_id,
            TaskCategory.user_id == user_id,
        )
    ).scalar_one_or_none()

    if category is None:
        raise LookupError("Category not found.")

    updates = data.model_dump(exclude_unset=True)

    if not updates:
        raise ValueError(
            "At least one category field must be provided."
        )

    for field, value in updates.items():
        setattr(category, field, value)

    try:
        db.flush()
        db.commit()
        db.refresh(category)
        return category

    except IntegrityError as exc:
        db.rollback()
        raise ValueError(
            "A category with this name already exists."
        ) from exc

    except SQLAlchemyError:
        db.rollback()
        raise


def delete_category(db, user_id: int, category_id: int):
    category = db.execute(
        select(TaskCategory).where(
            TaskCategory.category_id == category_id,
            TaskCategory.user_id == user_id,
        )
    ).scalar_one_or_none()

    if category is None:
        raise LookupError("Category not found.")

    try:
        db.delete(category)
        db.commit()
        return True

    except SQLAlchemyError:
        db.rollback()
        raise
