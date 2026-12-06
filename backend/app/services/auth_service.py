from datetime import datetime, timedelta
import hashlib

from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.otp import generate_otp, hash_otp
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    verify_token,
)
from app.models.otp_verification import OTPVerification
from app.models.user import User
from app.models.refresh_token import RefreshToken
from app.services.task_category_service import create_default_categories
from app.schemas.auth import (
    RegisterRequest,
    LoginRequest,
    ForgotPasswordRequest,
    ResetPasswordRequest,
)
from app.services.otp_service import (
    generate_and_store_otp,
    verify_stored_otp,
)
from app.services.otp_delivery_service import (
    send_email_otp,
    send_sms_otp,
)


OTP_EXPIRY_MINUTES = 5


def register_user(
    db: Session,
    data: RegisterRequest,
):
    try:
        email = str(data.email).strip().lower()
        mobile_number = data.mobile_number.strip()

        existing_user = db.execute(
            select(User).where(
                or_(
                    User.email == email,
                    User.mobile_number == mobile_number,
                )
            )
        ).scalar_one_or_none()

        if existing_user is not None:
            if existing_user.email == email:
                raise ValueError("Email is already registered")

            raise ValueError("Mobile number is already registered")

        user = User(
            full_name=data.full_name,
            email=email,
            mobile_number=mobile_number,
            password_hash=hash_password(data.password),
            email_verified=0,
            mobile_verified=0,
            account_status="pending",
            profile_photo=data.profile_photo,
        )

        db.add(user)
        db.flush()

        create_default_categories(
            db=db,
            user_id=user.user_id,
        )

        email_otp = generate_otp()
        sms_otp = generate_otp()

        now = datetime.utcnow()
        expires_at = now + timedelta(
            minutes=OTP_EXPIRY_MINUTES
        )

        email_record = OTPVerification(
            user_id=user.user_id,
            verification_type="email",
            purpose="registration",
            otp_hash=hash_otp(email_otp),
            expires_at=expires_at,
            attempts=0,
            is_used=0,
        )

        sms_record = OTPVerification(
            user_id=user.user_id,
            verification_type="sms",
            purpose="registration",
            otp_hash=hash_otp(sms_otp),
            expires_at=expires_at,
            attempts=0,
            is_used=0,
        )

        db.add_all([email_record, sms_record])

        db.commit()
        db.refresh(user)

        return user, email_otp, sms_otp

    except ValueError:
        db.rollback()
        raise

    except IntegrityError:
        db.rollback()
        raise ValueError(
            "Email or mobile number is already registered"
        )

    except Exception:
        db.rollback()
        raise


def verify_registration_otp(
    db: Session,
    user_id: int,
    verification_type: str,
    otp: str,
):
    if verification_type not in ("email", "sms"):
        raise ValueError("Invalid verification type")

    try:
        user = db.execute(
            select(User)
            .where(User.user_id == user_id)
            .with_for_update()
        ).scalar_one_or_none()

        if user is None:
            raise ValueError("User not found")

        if user.account_status != "pending":
            raise ValueError(
                "Account is not pending verification"
            )

        verified = verify_stored_otp(
            db=db,
            user_id=user_id,
            verification_type=verification_type,
            purpose="registration",
            otp=otp,
            commit_on_success=False,
        )

        if not verified:
            raise ValueError("Invalid or expired OTP")

        if verification_type == "email":
            user.email_verified = 1
        else:
            user.mobile_verified = 1

        if user.email_verified and user.mobile_verified:
            user.account_status = "active"

        db.commit()
        db.refresh(user)

        return user

    except Exception:
        db.rollback()
        raise


def resend_otp(
    db: Session,
    user_id: int,
    verification_type: str,
    purpose: str,
):
    if verification_type not in ("email", "sms"):
        raise ValueError("Invalid verification type")

    if purpose not in ("registration", "password_reset"):
        raise ValueError("Invalid OTP purpose")

    try:
        user = db.execute(
            select(User)
            .where(User.user_id == user_id)
            .with_for_update()
        ).scalar_one_or_none()

        if user is None:
            raise ValueError("User not found")

        if purpose == "registration":
            if user.account_status != "pending":
                raise ValueError(
                    "Account is not pending verification"
                )

            if verification_type == "email" and user.email_verified:
                raise ValueError("Email is already verified")

            if verification_type == "sms" and user.mobile_verified:
                raise ValueError("Mobile number is already verified")

        elif purpose == "password_reset":
            if user.account_status != "active":
                raise ValueError(
                    "Account is not eligible for password reset"
                )

            if verification_type == "email" and not user.email_verified:
                raise ValueError("Email is not verified")

            if verification_type == "sms" and not user.mobile_verified:
                raise ValueError("Mobile number is not verified")

        otp = generate_and_store_otp(
            db=db,
            user_id=user_id,
            verification_type=verification_type,
            purpose=purpose,
        )

        from app.services.otp_service import invalidate_issued_otp

        try:
            if verification_type == "email":
                sent = send_email_otp(user.email, otp)
            else:
                sent = send_sms_otp(user.mobile_number, otp)
        except Exception as delivery_error:
            invalidate_issued_otp(
                db=db,
                user_id=user_id,
                verification_type=verification_type,
                purpose=purpose,
                otp=otp,
            )
            raise RuntimeError("OTP delivery failed") from delivery_error

        if not sent:
            invalidate_issued_otp(
                db=db,
                user_id=user_id,
                verification_type=verification_type,
                purpose=purpose,
                otp=otp,
            )
            raise RuntimeError("OTP delivery failed")

        db.refresh(user)
        return user

    except Exception:
        db.rollback()
        raise


def login_user(
    db: Session,
    data: LoginRequest,
    client_ip: str,
):
    from app.services.login_attempt_service import (
        check_login_rate_limits,
        record_login_failure,
        reset_identifier_attempts,
    )

    identifier = data.identifier.strip()

    try:
        check_login_rate_limits(db, identifier, client_ip)

        user = db.execute(
            select(User).where(
                or_(
                    User.email == identifier.lower(),
                    User.mobile_number == identifier,
                )
            )
        ).scalar_one_or_none()

        if user is None:
            record_login_failure(db, identifier, client_ip)
            raise ValueError(
                "Invalid email/mobile number or password"
            )

        if not verify_password(data.password, user.password_hash):
            record_login_failure(db, identifier, client_ip)
            raise ValueError(
                "Invalid email/mobile number or password"
            )

        if user.account_status != "active":
            raise PermissionError(
                "Account is not active. Complete verification or contact support."
            )

        if not user.email_verified or not user.mobile_verified:
            raise PermissionError(
                "Email and mobile verification are required."
            )

        access_token = create_access_token(
            subject=str(user.user_id),
            token_version=user.token_version,
        )
        refresh_token = create_refresh_token(
            subject=str(user.user_id)
        )

        refresh_payload = verify_token(
            token=refresh_token,
            expected_type="refresh",
        )

        if not refresh_payload or not refresh_payload.get("exp"):
            raise RuntimeError("Refresh token generation failed")

        refresh_record = RefreshToken(
            user_id=user.user_id,
            token_hash=hashlib.sha256(
                refresh_token.encode("utf-8")
            ).hexdigest(),
            expires_at=datetime.utcfromtimestamp(
                refresh_payload["exp"]
            ),
        )

        db.add(refresh_record)
        reset_identifier_attempts(db, identifier)
        db.commit()

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "user": {
                "user_id": user.user_id,
                "full_name": user.full_name,
                "email": user.email,
                "mobile_number": user.mobile_number,
                "account_status": user.account_status,
            },
        }

    except Exception:
        db.rollback()
        raise






def forgot_password(
    db: Session,
    data: ForgotPasswordRequest,
):
    identifier = data.identifier.strip()

    try:
        user = db.execute(
            select(User).where(
                or_(
                    User.email == identifier.lower(),
                    User.mobile_number == identifier,
                )
            )
        ).scalar_one_or_none()

        if user is None:
            return True

        if user.account_status != "active":
            return True

        if data.verification_type == "email":
            if not user.email_verified:
                return True
        else:
            if not user.mobile_verified:
                return True

        otp = generate_and_store_otp(
            db=db,
            user_id=user.user_id,
            verification_type=data.verification_type,
            purpose="password_reset",
        )

        from app.services.otp_service import invalidate_issued_otp

        try:
            if data.verification_type == "email":
                sent = send_email_otp(user.email, otp)
            else:
                sent = send_sms_otp(user.mobile_number, otp)
        except Exception as delivery_error:
            invalidate_issued_otp(
                db=db,
                user_id=user.user_id,
                verification_type=data.verification_type,
                purpose="password_reset",
                otp=otp,
            )
            raise RuntimeError("OTP delivery failed") from delivery_error

        if not sent:
            invalidate_issued_otp(
                db=db,
                user_id=user.user_id,
                verification_type=data.verification_type,
                purpose="password_reset",
                otp=otp,
            )
            raise RuntimeError("OTP delivery failed")

        return True

    except Exception:
        db.rollback()
        raise


def reset_password(
    db: Session,
    data: ResetPasswordRequest,
) -> bool:
    try:
        user = db.execute(
            select(User)
            .where(User.user_id == data.user_id)
            .with_for_update()
        ).scalar_one_or_none()

        if user is None:
            raise ValueError("Invalid password reset request")

        if user.account_status != "active":
            raise ValueError("Account is not active")

        if data.verification_type == "email" and not user.email_verified:
            raise ValueError("Email is not verified")

        if data.verification_type == "sms" and not user.mobile_verified:
            raise ValueError("Mobile number is not verified")

        verified = verify_stored_otp(
            db=db,
            user_id=data.user_id,
            verification_type=data.verification_type,
            purpose="password_reset",
            otp=data.otp,
            commit_on_success=False,
        )

        if not verified:
            raise ValueError("Invalid or expired OTP")

        user.password_hash = hash_password(data.new_password)
        user.token_version += 1

        db.query(RefreshToken).filter(
            RefreshToken.user_id == user.user_id,
            RefreshToken.revoked_at.is_(None),
        ).update(
            {RefreshToken.revoked_at: datetime.utcnow()},
            synchronize_session=False,
        )

        db.commit()
        db.refresh(user)
        return True

    except Exception:
        db.rollback()
        raise


def refresh_session(db: Session, raw_token: str) -> dict:
    payload = verify_token(raw_token, expected_type="refresh")
    if payload is None:
        raise ValueError("Invalid or expired refresh token")

    try:
        user_id = int(payload["sub"])
        if user_id <= 0:
            raise ValueError
    except (ValueError, TypeError, KeyError):
        raise ValueError("Invalid refresh token subject")

    token_hash = hashlib.sha256(
        raw_token.encode("utf-8")
    ).hexdigest()

    try:
        # Consistent lock order: User first, then RefreshToken.
        user = db.execute(
            select(User)
            .where(User.user_id == user_id)
            .with_for_update()
        ).scalar_one_or_none()

        if user is None:
            raise ValueError("Refresh token is not recognized")

        stored = db.execute(
            select(RefreshToken)
            .where(
                RefreshToken.user_id == user_id,
                RefreshToken.token_hash == token_hash,
            )
            .with_for_update()
        ).scalar_one_or_none()

        if stored is None:
            raise ValueError("Refresh token is not recognized")

        now = datetime.utcnow()

        if stored.revoked_at is not None:
            db.query(RefreshToken).filter(
                RefreshToken.user_id == user_id,
                RefreshToken.revoked_at.is_(None),
            ).update(
                {RefreshToken.revoked_at: now},
                synchronize_session=False,
            )
            db.commit()
            raise ValueError(
                "Refresh token reuse detected. Please log in again."
            )

        if stored.expires_at <= now:
            stored.revoked_at = now
            db.commit()
            raise ValueError("Refresh token has expired")

        if (
            user.account_status != "active"
            or not user.email_verified
            or not user.mobile_verified
        ):
            raise PermissionError(
                "User account is not eligible for access"
            )

        new_access_token = create_access_token(
            subject=str(user_id),
            token_version=user.token_version,
        )
        new_refresh_token = create_refresh_token(str(user_id))

        new_payload = verify_token(
            new_refresh_token,
            expected_type="refresh",
        )
        if not new_payload or not new_payload.get("exp"):
            raise RuntimeError("Refresh token generation failed")

        replacement = RefreshToken(
            user_id=user_id,
            token_hash=hashlib.sha256(
                new_refresh_token.encode("utf-8")
            ).hexdigest(),
            expires_at=datetime.utcfromtimestamp(new_payload["exp"]),
        )

        db.add(replacement)
        db.flush()

        stored.revoked_at = now
        stored.replaced_by_token_id = replacement.token_id

        db.commit()

        return {
            "access_token": new_access_token,
            "refresh_token": new_refresh_token,
            "token_type": "bearer",
        }

    except Exception:
        if db.in_transaction():
            db.rollback()
        raise


def logout_session(db: Session, raw_token: str) -> bool:
    payload = verify_token(raw_token, expected_type="refresh")
    if payload is None:
        raise ValueError("Invalid or expired refresh token")

    try:
        user_id = int(payload["sub"])
        if user_id <= 0:
            raise ValueError
    except (ValueError, TypeError, KeyError):
        raise ValueError("Invalid refresh token subject")

    token_hash = hashlib.sha256(
        raw_token.encode("utf-8")
    ).hexdigest()

    try:
        # Keep the same lock order used by refresh and password reset.
        user = db.execute(
            select(User)
            .where(User.user_id == user_id)
            .with_for_update()
        ).scalar_one_or_none()

        if user is None:
            raise ValueError("Refresh token is not recognized")

        stored = db.execute(
            select(RefreshToken)
            .where(
                RefreshToken.user_id == user_id,
                RefreshToken.token_hash == token_hash,
            )
            .with_for_update()
        ).scalar_one_or_none()

        if stored is None:
            raise ValueError("Refresh token is not recognized")

        if stored.revoked_at is None:
            stored.revoked_at = datetime.utcnow()

        db.commit()
        return True

    except Exception:
        if db.in_transaction():
            db.rollback()
        raise
