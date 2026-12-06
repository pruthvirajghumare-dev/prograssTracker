import io
import re
import secrets
import uuid
from contextlib import redirect_stdout

from sqlalchemy import text
from fastapi.testclient import TestClient

from app.core.config import settings
from app.db.session import engine
from app.main import app


EXPECTED_DB = "progress_tracker_auth_regression_tmp"
BASE = "/api/v1/auth"

passed = 0
failed = 0


def check(name, condition, detail=""):
    global passed, failed

    if condition:
        passed += 1
        print(f"PASS: {name}")
    else:
        failed += 1
        print(f"FAIL: {name}" + (f" — {detail}" if detail else ""))


def capture_request(client, method, path, **kwargs):
    output = io.StringIO()

    with redirect_stdout(output):
        response = getattr(client, method)(path, **kwargs)

    return response, output.getvalue()


def extract_otp(output, label):
    match = re.search(rf"{label} OTP:\s*(\d{{6}})", output)
    if not match:
        raise AssertionError(f"{label} OTP was not captured from mock delivery")
    return match.group(1)


print("\n===== FINAL AUTHENTICATION API REGRESSION =====")

# Strict database safety guard before any API request.
if settings.DB_NAME != EXPECTED_DB:
    raise SystemExit(
        f"ABORT: Configured DB is {settings.DB_NAME!r}, "
        f"expected {EXPECTED_DB!r}"
    )

with engine.connect() as connection:
    actual_db = connection.execute(text("SELECT DATABASE()")).scalar()

if actual_db != EXPECTED_DB:
    raise SystemExit(
        f"ABORT: Connected DB is {actual_db!r}, expected {EXPECTED_DB!r}"
    )

print(f"PASS: Database safety guard — {actual_db}")

unique = uuid.uuid4().hex[:12]
email = f"pt.regression.{unique}@example.com"
mobile = "9" + str(secrets.randbelow(900000000) + 100000000)

old_password = "Regression#Old2026"
new_password = "Regression#New2026"
updated_name = "Progress Tracker Regression User"

with TestClient(app) as client:

    # 1. Registration and OTP capture.
    registration_payload = {
        "full_name": "Progress Tracker Test User",
        "email": email,
        "mobile_number": mobile,
        "password": old_password,
        "confirm_password": old_password,
    }

    response, delivery_output = capture_request(
        client, "post", f"{BASE}/register",
        json=registration_payload,
    )

    check("Registration API", response.status_code == 201,
          f"HTTP {response.status_code}: {response.text[:300]}")

    if response.status_code != 201:
        raise SystemExit("STOP: Registration failed; dependent tests cannot run.")

    registration_data = response.json().get("data", {})
    user_id = registration_data.get("user_id")

    check("Registration returns user_id", isinstance(user_id, int))

    if not isinstance(user_id, int):
        raise SystemExit("STOP: Registration response did not contain data.user_id.")

    email_otp = extract_otp(delivery_output, "Email")
    sms_otp = extract_otp(delivery_output, "SMS")
    check("Mock registration OTPs captured", True)

    # 2. Duplicate registration must be rejected.
    duplicate_response = client.post(
        f"{BASE}/register",
        json=registration_payload,
    )
    check(
        "Duplicate registration rejected",
        duplicate_response.status_code == 409,
        f"HTTP {duplicate_response.status_code}",
    )

    # 3. Verify email OTP.
    response = client.post(
        f"{BASE}/verify-otp",
        json={
            "user_id": user_id,
            "otp": email_otp,
            "verification_type": "email",
            "purpose": "registration",
        },
    )
    check(
        "Email OTP verification",
        response.status_code == 200
        and response.json().get("data", {}).get("email_verified") is True,
        f"HTTP {response.status_code}: {response.text[:300]}",
    )

    # 4. Verify SMS OTP.
    response = client.post(
        f"{BASE}/verify-otp",
        json={
            "user_id": user_id,
            "otp": sms_otp,
            "verification_type": "sms",
            "purpose": "registration",
        },
    )
    check(
        "SMS OTP verification and account activation",
        response.status_code == 200
        and response.json().get("data", {}).get("mobile_verified") is True
        and response.json().get("data", {}).get("account_status") == "active",
        f"HTTP {response.status_code}: {response.text[:300]}",
    )

    # 5. Invalid password must be rejected.
    response = client.post(
        f"{BASE}/login",
        json={"identifier": email, "password": "Wrong#Password2026"},
    )
    check(
        "Invalid login credentials rejected",
        response.status_code == 401,
        f"HTTP {response.status_code}",
    )

    # 6. Valid login.
    response = client.post(
        f"{BASE}/login",
        json={"identifier": email, "password": old_password},
    )
    check("Login with registered email", response.status_code == 200,
          f"HTTP {response.status_code}: {response.text[:300]}")

    if response.status_code != 200:
        raise SystemExit("STOP: Login failed; token tests cannot run.")

    login_data = response.json()["data"]
    access_token = login_data["access_token"]
    refresh_token = login_data["refresh_token"]

    check(
        "Login returns access and refresh tokens",
        bool(access_token) and bool(refresh_token),
    )

    # 7. Protected profile GET.
    headers = {"Authorization": f"Bearer {access_token}"}
    response = client.get("/api/v1/users/me", headers=headers)

    check(
        "Protected profile GET",
        response.status_code == 200
        and response.json().get("email") == email,
        f"HTTP {response.status_code}: {response.text[:300]}",
    )

    # 8. Profile PATCH.
    response = client.patch(
        "/api/v1/users/me",
        headers=headers,
        json={"full_name": updated_name},
    )
    check(
        "Protected profile PATCH",
        response.status_code == 200
        and response.json().get("full_name") == updated_name,
        f"HTTP {response.status_code}: {response.text[:300]}",
    )

    # 9. Refresh token rotation.
    response = client.post(
        f"{BASE}/refresh",
        json={"refresh_token": refresh_token},
    )
    check(
        "Refresh token rotation",
        response.status_code == 200,
        f"HTTP {response.status_code}: {response.text[:300]}",
    )

    if response.status_code != 200:
        raise SystemExit("STOP: Refresh failed; replay test cannot run.")

    rotated_data = response.json()["data"]
    rotated_access = rotated_data["access_token"]
    rotated_refresh = rotated_data["refresh_token"]

    check(
        "Refresh returns replacement tokens",
        bool(rotated_access)
        and bool(rotated_refresh)
        and rotated_refresh != refresh_token,
    )

    # 10. Replay the already-rotated token.
    response = client.post(
        f"{BASE}/refresh",
        json={"refresh_token": refresh_token},
    )
    check(
        "Refresh-token replay rejected",
        response.status_code == 401,
        f"HTTP {response.status_code}: {response.text[:300]}",
    )

    # Replay detection revokes remaining active refresh tokens.
    # Use a fresh login for the password-reset stage.

    # 11. Forgot password and capture development mock OTP.
    response, reset_output = capture_request(
        client,
        "post",
        f"{BASE}/forgot-password",
        json={
            "identifier": email,
            "verification_type": "email",
        },
    )

    check(
        "Forgot-password request",
        response.status_code == 200,
        f"HTTP {response.status_code}: {response.text[:300]}",
    )

    if response.status_code != 200:
        raise SystemExit("STOP: Forgot-password request failed.")

    reset_otp = extract_otp(reset_output, "Email")
    check("Mock password-reset OTP captured", True)

    # 12. Reset password.
    response = client.post(
        f"{BASE}/reset-password",
        json={
            "user_id": user_id,
            "verification_type": "email",
            "otp": reset_otp,
            "new_password": new_password,
            "confirm_password": new_password,
        },
    )
    check(
        "Password reset",
        response.status_code == 200,
        f"HTTP {response.status_code}: {response.text[:300]}",
    )

    if response.status_code != 200:
        raise SystemExit("STOP: Password reset failed.")

    # 13. Old access token must fail after token_version increments.
    response = client.get(
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    check(
        "Old access token rejected after password reset",
        response.status_code == 401,
        f"HTTP {response.status_code}",
    )

    # 14. Old password must fail.
    response = client.post(
        f"{BASE}/login",
        json={"identifier": email, "password": old_password},
    )
    check(
        "Old password rejected",
        response.status_code == 401,
        f"HTTP {response.status_code}",
    )

    # 15. New password must work.
    response = client.post(
        f"{BASE}/login",
        json={"identifier": email, "password": new_password},
    )
    check(
        "New password login",
        response.status_code == 200,
        f"HTTP {response.status_code}: {response.text[:300]}",
    )

    if response.status_code != 200:
        raise SystemExit("STOP: New-password login failed.")

    latest_refresh = response.json()["data"]["refresh_token"]

    # 16. Logout.
    response = client.post(
        f"{BASE}/logout",
        json={"refresh_token": latest_refresh},
    )
    check(
        "Logout",
        response.status_code == 200,
        f"HTTP {response.status_code}: {response.text[:300]}",
    )

    # 17. Logged-out refresh token must be rejected.
    response = client.post(
        f"{BASE}/refresh",
        json={"refresh_token": latest_refresh},
    )
    check(
        "Logged-out refresh token rejected",
        response.status_code == 401,
        f"HTTP {response.status_code}",
    )


print("\n===== REGRESSION SUMMARY =====")
print(f"Passed: {passed}")
print(f"Failed: {failed}")
print(f"Total:  {passed + failed}")

if failed:
    raise SystemExit("RESULT: REGRESSION TEST FAILED")

print("RESULT: FINAL AUTHENTICATION API REGRESSION PASSED")
print("NOTE: All test records belong to the temporary regression database.")
print("NOTE: OTP delivery was tested using the development mock only.")
