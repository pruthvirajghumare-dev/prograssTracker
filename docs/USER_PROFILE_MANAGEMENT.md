# Progress Tracker — User Profile Management

**Document Version:** 1.0
**Last Updated:** 06 December 2026
**Module:** Backend — User Profile Management
**Status:** Implemented and Tested

---

## 1. Overview

The User Profile Management module provides authenticated users
with endpoints to view their profile and update supported profile
fields.

The implementation is part of the Progress Tracker FastAPI backend.

## 2. API Endpoints

Base path: `/api/v1/users`

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/me` | Retrieve the authenticated user's profile |
| PATCH | `/me` | Update supported profile fields |

Both endpoints require authentication.

## 3. Profile Response Fields

The profile response includes:

- `user_id`
- `full_name`
- `email`
- `mobile_number`
- `email_verified`
- `mobile_verified`
- `account_status`
- `profile_photo`
- `created_at`
- `updated_at`

The response schema reads values from the User model.

## 4. Supported Update Fields

### 4.1 Full Name

- Optional in the PATCH request.
- Must contain 1–100 characters.
- Leading and trailing whitespace is removed.
- Whitespace-only values are rejected.
- Explicit null values are rejected.

### 4.2 Profile Photo Reference

- Optional string with a maximum length of 255 characters.
- Leading and trailing whitespace is removed.
- A blank value is normalized to null.
- Null can be used to clear the existing reference.

**Limitation:** This implementation stores a profile photo reference
as a string. It does not upload, store, resize, or serve image files.

## 5. Validation and Error Handling

| Condition | HTTP Status |
|---|---:|
| Successful profile retrieval | 200 |
| Successful profile update | 200 |
| Empty PATCH payload | 400 |
| Invalid profile field | 422 |
| Missing or invalid authentication | 401 |
| Ineligible account | 403 |
| SQLAlchemy database operation failure | 500 |

The API rejects an empty update payload and does not allow
`full_name` to be explicitly set to null.

## 6. Authorization

The endpoints use the existing `get_current_user` dependency.

Access requires:
- A valid access token.
- A valid user identifier.
- A matching token version.
- An active account.
- Verified email and mobile number.

Requests without authentication are rejected.

## 7. Database Transaction Handling

Profile updates use the following database operation sequence:

1. Apply validated fields to the authenticated user.
2. Flush pending changes.
3. Refresh the user object.
4. Commit the transaction.
5. Roll back and return HTTP 500 if a SQLAlchemy error occurs.

No main database migration was required for these profile fields.

## 8. Verification Results

The following test results were supplied during module verification:

| Test Group | Passed | Failed |
|---|---:|---:|
| Schema validation | 9 | 0 |
| Functional tests | 8 | 0 |
| FastAPI HTTP tests | 7 | 0 |
| Authorization tests | 3 | 0 |
| **Total** | **27** | **0** |

Additional verification:
- Python compilation passed.
- Profile update and clearing behavior passed.
- Database rollback behavior passed.
- Missing-authentication checks passed.
- No real database writes were performed by these tests.

## 9. Scope Limitations and Future Work

The following broader SRS features are not implemented by this
module:

- Profile image file upload and storage.
- Email address change with re-verification.
- Mobile number change with re-verification.
- Theme preference management.
- Notification preference management.
- Additional account settings.

These features must be implemented and tested separately
before being marked complete.

---

**End of Document**
