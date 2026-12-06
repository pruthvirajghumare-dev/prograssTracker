from argon2 import PasswordHasher
from datetime import datetime, timedelta

from sqlalchemy import or_, select, update
from sqlalchemy.orm import Session

from app.core.otp import generate_otp, hash_otp, verify_otp
from app.models.otp_verification import OTPVerification
from app.models.user import User


OTP_EXPIRY_MINUTES = 5
OTP_MAX_ATTEMPTS = 5
OTP_RESEND_COOLDOWN_SECONDS = 60


def generate_and_store_otp(
    db: Session,
    user_id: int,
    verification_type: str,
    purpose: str,
) -> str:

    if verification_type not in ("email", "sms"):
        raise ValueError("Invalid verification type")

    if purpose not in ("registration", "password_reset"):
        raise ValueError("Invalid OTP purpose")

    try:
        # Lock user row to serialize OTP generation.
        user = db.execute(
            select(User)
            .where(User.user_id == user_id)
            .with_for_update()
        ).scalar_one_or_none()

        if user is None:
            raise ValueError("User not found")

        now = datetime.utcnow()

        # Get the latest OTP, including already-used records.
        latest_otp = db.execute(
            select(OTPVerification)
            .where(
                OTPVerification.user_id == user_id,
                OTPVerification.verification_type == verification_type,
                OTPVerification.purpose == purpose,
            )
            .order_by(OTPVerification.otp_id.desc())
            .limit(1)
            .with_for_update()
        ).scalar_one_or_none()

        # Enforce resend cooldown.
        if latest_otp is not None:
            original_created_at = (
                latest_otp.expires_at
                - timedelta(minutes=OTP_EXPIRY_MINUTES)
            )

            cooldown_end = (
                original_created_at
                + timedelta(seconds=OTP_RESEND_COOLDOWN_SECONDS)
            )

            if now < cooldown_end:
                raise ValueError(
                    "Please wait before requesting another OTP"
                )

        # Invalidate every previous unused OTP.
        db.execute(
            update(OTPVerification)
            .where(
                OTPVerification.user_id == user_id,
                OTPVerification.verification_type == verification_type,
                OTPVerification.purpose == purpose,
                or_(
                    OTPVerification.is_used == 0,
                    OTPVerification.is_used.is_(None),
                ),
            )
            .values(is_used=1)
        )

        otp = generate_otp()

        otp_record = OTPVerification(
            user_id=user_id,
            verification_type=verification_type,
            purpose=purpose,
            otp_hash=hash_otp(otp),
            expires_at=now + timedelta(minutes=OTP_EXPIRY_MINUTES),
            attempts=0,
            is_used=0,
        )

        db.add(otp_record)
        db.commit()

        return otp

    except Exception:
        db.rollback()
        raise


def verify_stored_otp(
    db: Session,
    user_id: int,
    verification_type: str,
    purpose: str,
    otp: str,
    commit_on_success: bool = True,
) -> bool:

    if verification_type not in ("email", "sms"):
        return False

    if purpose not in ("registration", "password_reset"):
        return False

    statement = (
        select(OTPVerification)
        .where(
            OTPVerification.user_id == user_id,
            OTPVerification.verification_type == verification_type,
            OTPVerification.purpose == purpose,
            or_(
                OTPVerification.is_used == 0,
                OTPVerification.is_used.is_(None),
            ),
        )
        .order_by(OTPVerification.otp_id.desc())
        .limit(1)
        .with_for_update()
    )

    try:
        otp_record = db.execute(
            statement
        ).scalar_one_or_none()

        if otp_record is None:
            db.rollback()
            return False

        now = datetime.utcnow()

        if otp_record.expires_at <= now:
            db.rollback()
            return False

        if (otp_record.attempts or 0) >= OTP_MAX_ATTEMPTS:
            db.rollback()
            return False

        otp_record.attempts = (otp_record.attempts or 0) + 1

        if not verify_otp(otp, otp_record.otp_hash):
            db.commit()
            return False

        otp_record.is_used = 1
        otp_record.verified_at = now

        if commit_on_success:
            db.commit()
        return True

    except Exception:
        db.rollback()
        raise

def invalidate_issued_otp(
    db: Session,
    user_id: int,
    verification_type: str,
    purpose: str,
    otp: str,
) -> bool:
    """Invalidate the exact issued OTP using Argon2 verification."""

    try:
        records = db.execute(
            select(OTPVerification)
            .where(
                OTPVerification.user_id == user_id,
                OTPVerification.verification_type == verification_type,
                OTPVerification.purpose == purpose,
                OTPVerification.is_used == 0,
            )
            .order_by(OTPVerification.otp_id.desc())
        ).scalars().all()

        for record in records:
            try:
                matches = verify_otp(otp, record.otp_hash)
            except Exception:
                matches = False

            if matches:
                record.is_used = 1
                db.commit()
                return True

        raise ValueError("Issued OTP not found")

    except Exception:
        db.rollback()
        raise
