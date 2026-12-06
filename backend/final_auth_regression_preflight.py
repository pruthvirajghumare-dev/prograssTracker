import compileall
import sys

from app.core.otp import generate_otp, hash_otp, verify_otp
from app.db.session import Base
from app.models import (
    User,
    RefreshToken,
    LoginAttempt,
    OTPVerification,
)
from app.main import app


passed = 0
failed = 0


def check(name, callback):
    global passed, failed

    try:
        callback()
        print(f"PASS: {name}")
        passed += 1
    except Exception as exc:
        print(f"FAIL: {name}")
        print(f"     {type(exc).__name__}: {exc}")
        failed += 1


def test_python_compilation():
    assert compileall.compile_dir("app", quiet=1, force=True)


def test_otp_generation():
    otp = generate_otp()
    assert isinstance(otp, str)
    assert len(otp) == 6
    assert otp.isdigit()


def test_otp_hash_verification():
    otp = generate_otp()
    hashed = hash_otp(otp)

    assert hashed != otp
    assert verify_otp(otp, hashed) is True

    wrong_otp = "000000" if otp != "000000" else "000001"
    assert verify_otp(wrong_otp, hashed) is False


def test_invalid_otp_rejection():
    hashed = hash_otp("123456")

    for value in ["", "12345", "1234567", "abcdef", "12ab56"]:
        assert verify_otp(value, hashed) is False


def test_model_registration():
    expected = {
        "users",
        "refresh_tokens",
        "login_attempts",
        "otp_verifications",
    }

    registered = set(Base.metadata.tables.keys())
    missing = expected - registered

    assert not missing, f"Missing models: {sorted(missing)}"


def test_model_imports():
    assert all([
        User,
        RefreshToken,
        LoginAttempt,
        OTPVerification,
    ])


def test_fastapi_application():
    assert app is not None
    assert app.title == "Progress Tracker API"


def test_auth_router_registration():
    routes = [
        route for route in app.routes
        if hasattr(route, "path")
    ]

    expected = {
        "/api/v1/auth/register",
        "/api/v1/auth/verify-otp",
        "/api/v1/auth/resend-otp",
        "/api/v1/auth/login",
        "/api/v1/auth/forgot-password",
        "/api/v1/auth/reset-password",
        "/api/v1/auth/refresh",
        "/api/v1/auth/logout",
    }

    actual = {route.path for route in routes}
    missing = expected - actual

    assert not missing, f"Missing auth routes: {sorted(missing)}"

    for path in sorted(expected):
        print(f"     {path}")


def main():
    print("\n===== FINAL AUTH REGRESSION PREFLIGHT =====")
    print("Database writes: DISABLED")
    print("Main DB migration: NOT RUN\n")

    checks = [
        ("Python source compilation", test_python_compilation),
        ("OTP generation format", test_otp_generation),
        ("OTP Argon2 correct and incorrect verification",
         test_otp_hash_verification),
        ("Invalid OTP format rejection", test_invalid_otp_rejection),
        ("Authentication model registration", test_model_registration),
        ("Authentication model imports", test_model_imports),
        ("FastAPI application loading", test_fastapi_application),
        ("All expected authentication routes", test_auth_router_registration),
    ]

    for name, callback in checks:
        check(name, callback)

    print("\n===== PREFLIGHT SUMMARY =====")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Total:  {passed + failed}")

    if failed == 0:
        print("\nRESULT: PREFLIGHT PASSED")
        return 0

    print("\nRESULT: PREFLIGHT FAILED")
    return 1


if __name__ == "__main__":
    sys.exit(main())
