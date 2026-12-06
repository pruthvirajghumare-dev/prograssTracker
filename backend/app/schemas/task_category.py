
from datetime import datetime
from typing import Optional

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)


def validate_color(value):
    if value is None:
        return None

    value = value.strip()

    if not value:
        return None

    if len(value) != 7 or not value.startswith("#"):
        raise ValueError("Color code must use the #RRGGBB format.")

    try:
        int(value[1:], 16)
    except ValueError:
        raise ValueError("Color code must use the #RRGGBB format.")

    return value.upper()


class TaskCategoryCreateRequest(BaseModel):
    category_name: str = Field(min_length=1, max_length=100)
    color_code: Optional[str] = Field(default="#00BCD4", max_length=20)

    @field_validator("category_name")
    @classmethod
    def validate_category_name(cls, value):
        value = value.strip()

        if not value:
            raise ValueError("Category name cannot be empty.")

        return value

    @field_validator("color_code")
    @classmethod
    def validate_color_code(cls, value):
        return validate_color(value)


class TaskCategoryUpdateRequest(BaseModel):
    category_name: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=100,
    )
    color_code: Optional[str] = Field(
        default=None,
        max_length=20,
    )

    @field_validator("category_name")
    @classmethod
    def validate_category_name(cls, value):
        if value is None:
            return value

        value = value.strip()

        if not value:
            raise ValueError("Category name cannot be empty.")

        return value

    @field_validator("color_code")
    @classmethod
    def validate_color_code(cls, value):
        return validate_color(value)

    @model_validator(mode="after")
    def validate_explicit_nulls(self):
        if (
            "category_name" in self.model_fields_set
            and self.category_name is None
        ):
            raise ValueError("Category name cannot be null.")

        return self


class TaskCategoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    category_id: int
    category_name: str
    color_code: Optional[str]
    created_at: Optional[datetime]
