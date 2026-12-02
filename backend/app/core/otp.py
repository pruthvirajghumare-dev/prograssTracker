import re
import secrets

from app.core.security import password_hash


OTP_LENGTH = 6


def generate_otp() -> str:
    """Generate a secure 6-digit OTP."""
    return f"{secrets.randbelow(10 ** OTP_LENGTH):06d}"


def hash_otp(otp: str) -> str:
    """Hash a 6-digit OTP using Argon2."""
    if not re.fullmatch(r"[0-9]{6}", otp):
        raise ValueError("OTP must contain exactly 6 digits")

    return password_hash.hash(otp)


def verify_otp(plain_otp: str, hashed_otp: str) -> bool:
    """Verify a 6-digit OTP against its stored hash."""
    if not re.fullmatch(r"[0-9]{6}", plain_otp):
        return False

    return password_hash.verify(plain_otp, hashed_otp)