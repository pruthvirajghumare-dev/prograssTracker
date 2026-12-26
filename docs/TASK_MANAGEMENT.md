# Task Management Module

**Project:** Progress Tracker
**Module:** Task Management
**Status:** Core task CRUD, timezone handling, and recurrence management API implemented; occurrence processing and completion history remain pending.

---

## 1. Overview

The Task Management module allows authenticated users to create, view, update, complete, cancel, and delete their own tasks.

Tasks support:
- Title and optional description.
- Optional task category.
- Priority: Low, Medium, High, Urgent.
- Status: Pending, In Progress, Completed, Cancelled.
- Optional start and due dates.
- Search, filtering, and pagination.
- UTC-based datetime storage and explicit UTC API responses.

Task ownership is enforced using the authenticated user's ID.

## 2. API Endpoints

API version prefix: `/api/v1`
Task router prefix: `/tasks`

| Method | Endpoint | Purpose | Success |
|---|---|---|---|
| POST | `/tasks/` | Create a task | 201 |
| GET | `/tasks/` | List and filter tasks | 200 |
| GET | `/tasks/{task_id}` | Retrieve one task | 200 |
| PATCH | `/tasks/{task_id}` | Update task details | 200 |
| PATCH | `/tasks/{task_id}/status` | Update task status | 200 |
| DELETE | `/tasks/{task_id}` | Delete a task | 204 |
| POST | `/tasks/{task_id}/recurrence` | Create a recurrence rule for an owned task | 201 |
| GET | `/tasks/{task_id}/recurrence` | Retrieve an owned task recurrence rule | 200 |
| PATCH | `/tasks/recurrences/{recurrence_id}/deactivate` | Deactivate an owned recurrence rule | 200 |

All endpoints require authentication.

## 3. Request Validation

### 3.1 Task fields

- `title`: Required, trimmed, non-empty, maximum 200 characters.
- `description`: Optional.
- `category_id`: Optional; if supplied, it must belong to the authenticated user.
- `priority`: `low`, `medium`, `high`, or `urgent`. Defaults to `medium`.
- `status`: `pending`, `in_progress`, `completed`, or `cancelled`.
- `start_date`: Optional timezone-aware datetime.
- `due_date`: Optional timezone-aware datetime.

### 3.2 Date validation

- Naive datetime values without a timezone offset are rejected.
- When both dates are provided, the due date must not precede the start date.
- Updates validate the final combined start and due dates.
- An update with no fields is rejected.
- An explicitly null priority is rejected; omitting priority in a PATCH request is allowed.

### 3.3 Planned scheduling requirements

The recurrence management API supports Daily, Weekly, Monthly, and Custom Date recurrence rules.
Rule validation includes positive intervals, weekly weekday selection, and end dates that are not earlier than start dates.
Creation and deactivation are ownership-protected and use the existing recurrence service.
Automatic occurrence generation, recurrence editing, overdue identification, completion history, and reminders remain pending.

Overdue task identification is also required but is not yet implemented. A task is planned to be considered overdue when its due date/time has passed and its status is neither `completed` nor `cancelled`.

## 4. Task Ownership and Security

- Every task query is scoped to the authenticated user's ID.
- A user cannot retrieve, update, or delete another user's task.
- Category ownership is validated before assigning a category.
- The user ID is taken from the authenticated identity, not trusted from request input.
- Database failures during service operations trigger transaction rollback.

## 5. Filtering and Pagination

The task listing endpoint supports:
- Text search.
- Category filtering.
- Priority filtering.
- Status filtering.
- Due date range filtering.
- Page number and page size.

Date range filters require timezone-aware datetime values.

## 6. Task Status Behaviour

Supported statuses:

| Status | Meaning |
|---|---|
| `pending` | Task has not started |
| `in_progress` | Task is being worked on |
| `completed` | Task is completed |
| `cancelled` | Task is cancelled |

When a task first becomes completed, `completed_at` is recorded in UTC.

Repeated requests to mark an already completed task as completed preserve the original completion timestamp.

When a completed task is reopened or cancelled, its current `completed_at` value is cleared.

## 7. Timezone Strategy

**Policy: UTC Storage + Asia/Kolkata Display**

- API datetime inputs must include an explicit timezone offset.
- Incoming datetimes are normalized to UTC.
- MySQL `DATETIME` columns store UTC values without timezone metadata.
- MySQL database sessions use UTC (`+00:00`).
- API datetime responses include an explicit UTC offset (`+00:00`).
- Client applications are responsible for displaying timestamps in the user's selected timezone, initially Asia/Kolkata.

The task table had no existing task records during the initial timezone review. No existing task datetime migration was required at that time.

## 8. Database Compatibility

The existing task schema is used without a new schema migration for this module.

Relevant relationships:
- Task belongs to a user.
- Task may belong to a task category.
- Deleting a category sets the task's `category_id` to NULL.
- Deleting a user cascades to that user's tasks.

## 9. Verification

The following isolated verification results were reported during implementation:

| Verification | Result |
|---|---:|
| Task functional tests | 16/16 passed |
| Task HTTP tests | 26/26 passed |
| Timezone unit tests | 12/12 passed |
| Timezone HTTP tests | 13/13 passed |
| MySQL HTTP integration tests | 35/35 passed (isolated temporary MySQL database) |
| Python syntax compilation | Passed |
| `git diff --check` | Passed |

The task and timezone HTTP tests used isolated test databases/in-memory SQLite. The MySQL HTTP integration suite passed 35/35 checks against the isolated `progress_tracker_task_mysql_tmp` database. The test verified real MySQL persistence and HTTP API behaviour. It did not modify the main `progress_tracker_db` database and does not constitute production database verification.

## 10. Pending Work

The following items are not included in the completed core Task Management implementation:

- Daily, Weekly, Monthly, and Custom Date scheduling modes.
- Overdue task identification.
- Recurring task scheduling and occurrence generation.
- Task completion history records.
- Recurrence editing and deactivation workflows.
- Concurrency protection against duplicate recurrence generation.
- Reminder and notification integration.
- Production database verification (not run; the main database was intentionally left unchanged).

These features must be implemented and tested separately before being marked complete.

---

**Document status:** Core Task Management implementation documented. Pending features remain explicitly identified.
