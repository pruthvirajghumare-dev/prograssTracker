from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.db.dependencies import get_db

from app.schemas.auth import (
    RegisterRequest,
    OTPVerifyRequest,
    OTPResendRequest,
    LoginRequest,
    ForgotPasswordRequest,
    ResetPasswordRequest,
    RefreshTokenRequest,
)

from app.services.auth_service import (
    register_user,
    verify_registration_otp,
    resend_otp,
    login_user,
    forgot_password,
    reset_password,
    refresh_session,
    logout_session,
)

from app.services.otp_delivery_service import (
    send_email_otp,
    send_sms_otp,
)


from app.services.login_attempt_service import (
    RateLimitExceeded,
    consume_action_rate_limits,
)


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


@router.post(
    "/register",
    status_code=status.HTTP_201_CREATED,
)
def register(
    data: RegisterRequest,
    db: Session = Depends(get_db),
):
    try:
        user, email_otp, sms_otp = register_user(
            db=db,
            data=data,
        )

        from app.services.otp_service import invalidate_issued_otp

        try:
            email_sent = send_email_otp(user.email, email_otp)
            sms_sent = send_sms_otp(user.mobile_number, sms_otp)
        except Exception as delivery_error:
            invalidate_issued_otp(
                db=db,
                user_id=user.user_id,
                verification_type="email",
                purpose="registration",
                otp=email_otp,
            )
            invalidate_issued_otp(
                db=db,
                user_id=user.user_id,
                verification_type="sms",
                purpose="registration",
                otp=sms_otp,
            )
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="OTP delivery failed.",
            ) from delivery_error

        if not email_sent or not sms_sent:
            invalidate_issued_otp(
                db=db,
                user_id=user.user_id,
                verification_type="email",
                purpose="registration",
                otp=email_otp,
            )
            invalidate_issued_otp(
                db=db,
                user_id=user.user_id,
                verification_type="sms",
                purpose="registration",
                otp=sms_otp,
            )
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="OTP delivery failed.",
            )

        return {
            "success": True,
            "message": (
                "Registration successful. "
                "Email and mobile verification are pending."
            ),
            "data": {
                "user_id": user.user_id,
                "full_name": user.full_name,
                "email": user.email,
                "mobile_number": user.mobile_number,
                "account_status": user.account_status,
                "email_verified": bool(user.email_verified),
                "mobile_verified": bool(user.mobile_verified),
            },
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Registration could not be completed.",
        )


@router.post(
    "/verify-otp",
    status_code=status.HTTP_200_OK,
)
def verify_otp_endpoint(
    data: OTPVerifyRequest,
    db: Session = Depends(get_db),
):
    if data.purpose != "registration":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid verification purpose.",
        )

    try:
        user = verify_registration_otp(
            db=db,
            user_id=data.user_id,
            verification_type=data.verification_type,
            otp=data.otp,
        )

        return {
            "success": True,
            "message": "OTP verified successfully.",
            "data": {
                "user_id": user.user_id,
                "verification_type": data.verification_type,
                "email_verified": bool(user.email_verified),
                "mobile_verified": bool(user.mobile_verified),
                "account_status": user.account_status,
            },
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="OTP verification failed.",
        )


@router.post(
    "/resend-otp",
    status_code=status.HTTP_200_OK,
)
def resend_otp_endpoint(
    request: Request,
    data: OTPResendRequest,
    db: Session = Depends(get_db),
):
    try:
        client_ip = request.client.host if request.client else "unknown"

        consume_action_rate_limits(
            db,
            [
                (
                    "resend_user",
                    f"{data.user_id}:{data.verification_type}:{data.purpose}",
                    5,
                ),
                ("resend_ip", client_ip, 10),
            ],
        )

        user = resend_otp(
            db=db,
            user_id=data.user_id,
            verification_type=data.verification_type,
            purpose=data.purpose,
        )

        return {
            "success": True,
            "message": "OTP sent successfully.",
            "data": {
                "user_id": user.user_id,
                "verification_type": data.verification_type,
                "purpose": data.purpose,
            },
        }

    except RateLimitExceeded as exc:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=str(exc),
            headers={"Retry-After": str(exc.retry_after)},
        ) from exc

    except ValueError as exc:
        message = str(exc)

        if "wait before" in message.lower():
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=message,
            ) from exc

        if message == "User not found":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=message,
            ) from exc

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=message,
        ) from exc

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="OTP resend failed.",
        )


@router.post(
    "/login",
    status_code=status.HTTP_200_OK,
)
def login(
    request: Request,
    data: LoginRequest,
    db: Session = Depends(get_db),
):
    from app.services.login_attempt_service import RateLimitExceeded

    client_ip = request.client.host if request.client else "unknown"

    try:
        result = login_user(
            db=db,
            data=data,
            client_ip=client_ip,
        )

        return {
            "success": True,
            "message": "Login successful.",
            "data": result,
        }

    except RateLimitExceeded as exc:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=str(exc),
            headers={"Retry-After": str(exc.retry_after)},
        ) from exc

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

    except PermissionError as exc:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(exc),
        ) from exc

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Login could not be completed.",
        )




@router.post(
    "/forgot-password",
    status_code=status.HTTP_200_OK,
)
def forgot_password_endpoint(
    request: Request,
    data: ForgotPasswordRequest,
    db: Session = Depends(get_db),
):
    try:
        client_ip = request.client.host if request.client else "unknown"

        consume_action_rate_limits(
            db,
            [
                ("forgot_identifier", data.identifier.strip().lower(), 3),
                ("forgot_ip", client_ip, 10),
            ],
        )

        forgot_password(
            db=db,
            data=data,
        )

        return {
            "success": True,
            "message": (
                "If the account is eligible, "
                "password reset instructions have been sent."
            ),
        }

    except RateLimitExceeded as exc:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=str(exc),
            headers={"Retry-After": str(exc.retry_after)},
        ) from exc

    except ValueError as exc:
        message = str(exc)

        if "wait before" in message.lower():
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=message,
            ) from exc

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=message,
        ) from exc

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Password reset request could not be processed.",
        )


@router.post(
    "/reset-password",
    status_code=status.HTTP_200_OK,
)
def reset_password_endpoint(
    data: ResetPasswordRequest,
    db: Session = Depends(get_db),
):
    try:
        reset_password(
            db=db,
            data=data,
        )

        return {
            "success": True,
            "message": "Password reset successfully.",
        }

    except ValueError as exc:
        message = str(exc)

        if message == "Invalid password reset request":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=message,
            ) from exc

        if message == "Account is not active":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=message,
            ) from exc

        if message in (
            "Email is not verified",
            "Mobile number is not verified",
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=message,
            ) from exc

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=message,
        ) from exc

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Password reset could not be completed.",
        )

@router.post(
    "/refresh",
    status_code=status.HTTP_200_OK,
)
def refresh_access_token(
    data: RefreshTokenRequest,
    db: Session = Depends(get_db),
):
    try:
        result = refresh_session(
            db=db,
            raw_token=data.refresh_token,
        )

        return {
            "success": True,
            "message": "Session refreshed successfully.",
            "data": result,
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

    except PermissionError as exc:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(exc),
        ) from exc

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Session refresh could not be completed.",
        )


@router.post(
    "/logout",
    status_code=status.HTTP_200_OK,
)
def logout(
    data: RefreshTokenRequest,
    db: Session = Depends(get_db),
):
    try:
        logout_session(
            db=db,
            raw_token=data.refresh_token,
        )

        return {
            "success": True,
            "message": "Logged out successfully.",
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Logout could not be completed.",
        )
