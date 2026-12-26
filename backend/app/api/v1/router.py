from fastapi import APIRouter

from app.api.v1.endpoints import (
    auth,
    users,
    task_categories,
    tasks,
    task_recurrence,
    habits,
    goals,
    calendar,
    focus,
    journal,
    analytics,
    notifications,
    settings as settings_endpoints,
)


api_router = APIRouter()


# Authentication
api_router.include_router(auth.router)

# Users
api_router.include_router(users.router)

# Task Categories
api_router.include_router(task_categories.router)

# Tasks
api_router.include_router(tasks.router)
api_router.include_router(task_recurrence.router)

# Habits
api_router.include_router(habits.router)

# Goals
api_router.include_router(goals.router)

# Calendar
api_router.include_router(calendar.router)

# Focus Sessions
api_router.include_router(focus.router)

# Journal
api_router.include_router(journal.router)

# Analytics
api_router.include_router(analytics.router)

# Notifications
api_router.include_router(notifications.router)

# Settings
api_router.include_router(settings_endpoints.router)


@api_router.get("/")
def api_root():
    return {
        "success": True,
        "message": "Progress Tracker API v1 is working",
        "version": "1.0.0"
    }