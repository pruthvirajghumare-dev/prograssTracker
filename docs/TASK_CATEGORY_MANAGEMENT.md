# Task Category Management

## 1. Overview

Task Category Management allows each user to organize tasks using
personal categories. Categories are isolated by user ownership.

## 2. Default Categories

The system automatically creates these six categories for every new user:

- Study
- Work
- Personal
- Projects
- Health and Routine
- Other

Default categories are created inside the user registration transaction.
The category creation helper does not commit independently. If registration
fails, the category records are rolled back with the registration transaction.

Existing category names are checked before insertion to prevent duplicate
default categories.

## 3. Category Operations

Users can:

- View their own categories.
- Create custom categories.
- Rename existing categories.
- Update category colors.
- Delete categories.

Users cannot view, update, or delete categories owned by another user.

## 4. API Endpoints

All endpoints require an authenticated user.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/v1/task-categories/` | List own categories |
| POST | `/api/v1/task-categories/` | Create a category |
| PATCH | `/api/v1/task-categories/{category_id}` | Update a category |
| DELETE | `/api/v1/task-categories/{category_id}` | Delete a category |

## 5. Validation and Error Handling

- Category names are trimmed and cannot be blank.
- Category names are unique per user.
- Color values must use the `#RRGGBB` format.
- Color values are normalized to uppercase.
- Empty update requests are rejected.
- Duplicate category names return HTTP 409.
- Invalid request data returns HTTP 422.
- Categories not found for the authenticated user return HTTP 404.
- Successful deletion returns HTTP 204.

## 6. Deletion Behaviour

Deleting a category does not delete its associated tasks.
The task category reference is set to NULL through the database foreign-key
relationship (`ON DELETE SET NULL`).

## 7. Testing and Verification

Service-level functional tests: 8/8 PASS.

HTTP integration tests: 10/10 PASS.

The tests cover default category creation, duplicate prevention, create/list/
rename operations, validation, user isolation, registration transaction
rollback, and task preservation after category deletion.

Tests used isolated temporary SQLite databases. The main MySQL database was
not connected, and no migrations were run during these tests.

## 8. Scope Notes

Category management is implemented. Task CRUD operations, recurrence
processing, completion history integration, and reminder scheduling remain
separate implementation work.
