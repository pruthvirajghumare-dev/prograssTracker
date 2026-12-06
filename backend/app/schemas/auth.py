from typing import Literal, Optional

from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    field_validator,
    model_validator,
)


class RegisterRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    mobile_number: str = Field(min_length=10, max_length=15)
    password: str = Field(min_length=8, max_length=128)
    confirm_password: str = Field(min_length=8, max_length=128)
    profile_photo: Optional[str] = Field(default=None, max_length=255)

    @field_validator("full_name")
    @classmethod
    def validate_full_name(cls, value):
        value = value.strip()
        if not value:
            raise ValueError("Full name cannot be empty")
        return value

    @field_validator("mobile_number")
    @classmethod
    def validate_mobile_number(cls, value):
        value = value.strip()

        if not value.isdigit() and not (
            value.startswith("+") and value[1:].isdigit()
        ):
            raise ValueError("Invalid mobile number")

        digits = value.lstrip("+")
        if not 10 <= len(digits) <= 15:
            raise ValueError(
                "Mobile number must contain 10 to 15 digits"
            )

        return value

    @model_validator(mode="after")
    def validate_passwords(self):
        if self.password != self.confirm_password:
            raise ValueError("Passwords do not match")
        return self


class OTPVerifyRequest(BaseModel):
    user_id: int = Field(gt=0)
    otp: str = Field(pattern=r"^[0-9]{6}$")
    verification_type: Literal["email", "sms"]
    purpose: Literal["registration", "password_reset"]


class OTPResendRequest(BaseModel):
    user_id: int = Field(gt=0)
    verification_type: Literal["email", "sms"]
    purpose: Literal["registration", "password_reset"]


class LoginRequest(BaseModel):
    identifier: str = Field(min_length=3, max_length=150)
    password: str = Field(min_length=8, max_length=128)


class ForgotPasswordRequest(BaseModel):
    identifier: str = Field(min_length=3, max_length=150)
    verification_type: Literal["email", "sms"]


class ResetPasswordRequest(BaseModel):
    user_id: int = Field(gt=0)
    verification_type: Literal["email", "sms"]
    otp: str = Field(pattern=r"^[0-9]{6}$")
    new_password: str = Field(min_length=8, max_length=128)
    confirm_password: str = Field(min_length=8, max_length=128)

    @model_validator(mode="after")
    def validate_passwords(self):
        if self.new_password != self.confirm_password:
            raise ValueError("Passwords do not match")
        return self

class RefreshTokenRequest(BaseModel):
    refresh_token: str = Field(
        min_length=1,
        max_length=2048,
    )
