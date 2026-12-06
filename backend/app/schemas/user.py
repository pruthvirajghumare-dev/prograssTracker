from datetime import datetime
from typing import Optional

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    field_validator,
)


class UserProfileUpdateRequest(BaseModel):
    full_name: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=100,
    )
    profile_photo: Optional[str] = Field(
        default=None,
        max_length=255,
    )

    @field_validator("full_name")
    @classmethod
    def validate_full_name(cls, value):
        if value is not None:
            value = value.strip()
            if not value:
                raise ValueError("Full name cannot be empty.")
        return value

    @field_validator("profile_photo")
    @classmethod
    def validate_profile_photo(cls, value):
        if value is not None:
            value = value.strip()
            if not value:
                return None
        return value


class UserProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: int
    full_name: str
    email: EmailStr
    mobile_number: str
    email_verified: bool
    mobile_verified: bool
    account_status: str
    profile_photo: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
