from datetime import date, datetime
from typing import List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


RecurrenceType = Literal["daily", "weekly", "monthly", "custom"]


class TaskRecurrenceCreateRequest(BaseModel):
    """Validation schema for a task recurrence rule."""

    model_config = ConfigDict(extra="forbid")

    recurrence_type: RecurrenceType
    interval_value: int = Field(default=1, ge=1, le=365)
    selected_days: Optional[List[int]] = None
    start_date: date
    end_date: Optional[date] = None

    @field_validator("selected_days")
    @classmethod
    def validate_selected_days(cls, value):
        if value is None:
            return value

        if not value:
            raise ValueError("selected_days cannot be empty.")

        if len(value) != len(set(value)):
            raise ValueError("selected_days cannot contain duplicates.")

        if any(day < 0 or day > 6 for day in value):
            raise ValueError(
                "Weekdays must use Monday=0 through Sunday=6."
            )

        return sorted(value)

    @model_validator(mode="after")
    def validate_recurrence_rule(self):
        if self.recurrence_type == "weekly":
            if not self.selected_days:
                raise ValueError(
                    "Weekly recurrence requires selected_days."
                )
        elif self.selected_days is not None:
            raise ValueError(
                "selected_days is only allowed for weekly recurrence."
            )

        if self.end_date is not None and self.end_date < self.start_date:
            raise ValueError(
                "end_date must be on or after start_date."
            )

        return self


class TaskRecurrenceResponse(BaseModel):
    """API response schema for a stored recurrence rule."""

    model_config = ConfigDict(from_attributes=True)

    recurrence_id: int
    task_id: int
    recurrence_type: RecurrenceType
    interval_value: Optional[int]
    selected_days: Optional[List[int]]
    start_date: date
    end_date: Optional[date]
    next_occurrence: Optional[datetime]
    is_active: bool
