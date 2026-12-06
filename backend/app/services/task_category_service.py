
from sqlalchemy import select

from app.models.task_category import TaskCategory


DEFAULT_TASK_CATEGORIES = (
    "Study",
    "Work",
    "Personal",
    "Projects",
    "Health and Routine",
    "Other",
)


def create_default_categories(db, user_id: int) -> None:
    existing_names = set(
        db.execute(
            select(TaskCategory.category_name).where(
                TaskCategory.user_id == user_id
            )
        ).scalars().all()
    )

    categories = [
        TaskCategory(
            user_id=user_id,
            category_name=name,
        )
        for name in DEFAULT_TASK_CATEGORIES
        if name not in existing_names
    ]

    if categories:
        db.add_all(categories)
        db.flush()
