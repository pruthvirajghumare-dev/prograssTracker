from datetime import date, datetime, time
from zoneinfo import ZoneInfo

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.core.recurrence import calculate_next_occurrence_date
from app.models.task import Task
from app.models.task_recurrence import TaskRecurrence


BUSINESS_TIMEZONE = ZoneInfo("Asia/Kolkata")
MAX_RULES_PER_BATCH = 100
MAX_OCCURRENCES_PER_RULE = 366


def _validate_calendar_date(value, field_name):
    if not isinstance(value, date) or isinstance(value, datetime):
        raise ValueError(f"{field_name} must be a calendar date.")


def _date_marker(value):
    """Store a calendar-date marker as a naive midnight DATETIME."""
    return datetime.combine(value, time.min)


def _next_date(rule, after_date=None):
    return calculate_next_occurrence_date(
        recurrence_type=rule.recurrence_type,
        interval_value=rule.interval_value or 1,
        selected_days=rule.selected_days,
        start_date=rule.start_date,
        after_date=after_date,
        end_date=rule.end_date,
    )


def create_task_recurrence(db, task_id, user_id, data):
    """Create one recurrence rule for an authenticated user's parent task."""

    try:
        task = db.scalar(
            select(Task)
            .where(
                Task.task_id == task_id,
                Task.user_id == user_id,
            )
            .with_for_update()
        )

        if task is None:
            raise LookupError("Task not found.")

        existing = db.scalar(
            select(TaskRecurrence).where(
                TaskRecurrence.task_id == task_id
            )
        )

        if existing is not None:
            raise ValueError("A recurrence rule already exists for this task.")

        recurrence_type = data["recurrence_type"]
        interval_value = data.get("interval_value", 1)
        selected_days = data.get("selected_days")
        start_date = data["start_date"]
        end_date = data.get("end_date")

        _validate_calendar_date(start_date, "start_date")

        if end_date is not None:
            _validate_calendar_date(end_date, "end_date")

        first_date = calculate_next_occurrence_date(
            recurrence_type=recurrence_type,
            interval_value=interval_value,
            selected_days=selected_days,
            start_date=start_date,
            end_date=end_date,
        )

        if first_date is None:
            raise ValueError("No valid occurrence exists for this rule.")

        rule = TaskRecurrence(
            task_id=task_id,
            recurrence_type=recurrence_type,
            interval_value=interval_value,
            selected_days=selected_days,
            start_date=start_date,
            end_date=end_date,
            next_occurrence=_date_marker(first_date),
            is_active=1,
        )

        task.is_recurring = 1
        db.add(rule)
        db.flush()
        db.commit()
        db.refresh(rule)

        return rule

    except (ValueError, LookupError):
        db.rollback()
        raise

    except IntegrityError:
        db.rollback()
        raise ValueError(
            "A recurrence rule already exists or conflicts with database data."
        )

    except SQLAlchemyError:
        db.rollback()
        raise


def get_task_recurrence(db, task_id, user_id):
    """Get the recurrence rule for an authenticated user's parent task."""

    rule = db.scalar(
        select(TaskRecurrence)
        .join(Task, Task.task_id == TaskRecurrence.task_id)
        .where(
            TaskRecurrence.task_id == task_id,
            Task.user_id == user_id,
        )
    )

    if rule is None:
        raise LookupError("Recurrence rule not found.")

    return rule


def deactivate_task_recurrence(db, recurrence_id, user_id):
    """Deactivate a recurrence rule without deleting its history or tasks."""

    try:
        rule = db.scalar(
            select(TaskRecurrence)
            .join(Task, Task.task_id == TaskRecurrence.task_id)
            .where(
                TaskRecurrence.recurrence_id == recurrence_id,
                Task.user_id == user_id,
            )
            .with_for_update()
        )

        if rule is None:
            raise LookupError("Recurrence rule not found.")

        rule.is_active = 0
        db.commit()
        db.refresh(rule)

        return rule

    except LookupError:
        db.rollback()
        raise

    except SQLAlchemyError:
        db.rollback()
        raise


def process_due_occurrences(db, through_date=None, batch_size=100):
    """
    Generate due task occurrences.

    Calendar dates use Asia/Kolkata business dates.
    next_occurrence stores a naive midnight calendar-date marker.
    Each rule is locked while its occurrences and next date are updated.
    """

    if through_date is None:
        through_date = datetime.now(BUSINESS_TIMEZONE).date()

    _validate_calendar_date(through_date, "through_date")

    if (
        not isinstance(batch_size, int)
        or isinstance(batch_size, bool)
        or not 1 <= batch_size <= MAX_RULES_PER_BATCH
    ):
        raise ValueError(
            f"batch_size must be between 1 and {MAX_RULES_PER_BATCH}."
        )

    through_marker = _date_marker(through_date)

    try:
        # Fetch candidate IDs first; each rule is locked before processing.
        candidate_ids = db.scalars(
            select(TaskRecurrence.recurrence_id)
            .where(
                TaskRecurrence.is_active == 1,
                TaskRecurrence.next_occurrence.is_not(None),
                TaskRecurrence.next_occurrence <= through_marker,
            )
            .order_by(
                TaskRecurrence.next_occurrence,
                TaskRecurrence.recurrence_id,
            )
            .limit(batch_size)
        ).all()

        created_count = 0

        for recurrence_id in candidate_ids:
            rule = db.scalar(
                select(TaskRecurrence)
                .where(
                    TaskRecurrence.recurrence_id == recurrence_id,
                    TaskRecurrence.is_active == 1,
                )
                .with_for_update()
            )

            if rule is None or rule.next_occurrence is None:
                continue

            parent = db.scalar(
                select(Task).where(Task.task_id == rule.task_id)
            )

            if parent is None:
                rule.is_active = 0
                continue

            generated_for_rule = 0

            while (
                rule.next_occurrence is not None
                and rule.next_occurrence.date() <= through_date
                and generated_for_rule < MAX_OCCURRENCES_PER_RULE
            ):
                occurrence_date = rule.next_occurrence.date()

                # The unique database constraint remains the final safeguard.
                existing_id = db.scalar(
                    select(Task.task_id).where(
                        Task.recurrence_id == rule.recurrence_id,
                        Task.occurrence_date == occurrence_date,
                    )
                )

                if existing_id is None:
                    occurrence = Task(
                        user_id=parent.user_id,
                        category_id=parent.category_id,
                        title=parent.title,
                        description=parent.description,
                        priority=parent.priority,
                        status="pending",
                        start_date=None,
                        due_date=None,
                        is_recurring=0,
                        completed_at=None,
                        recurrence_id=rule.recurrence_id,
                        occurrence_date=occurrence_date,
                    )

                    db.add(occurrence)
                    db.flush()
                    created_count += 1

                next_date = _next_date(rule, after_date=occurrence_date)

                if next_date is None:
                    rule.next_occurrence = None
                    rule.is_active = 0
                    break

                rule.next_occurrence = _date_marker(next_date)
                generated_for_rule += 1

        db.commit()
        return created_count

    except IntegrityError:
        db.rollback()
        raise ValueError(
            "Occurrence generation encountered a database uniqueness conflict."
        )

    except SQLAlchemyError:
        db.rollback()
        raise
