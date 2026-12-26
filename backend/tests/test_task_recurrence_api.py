import unittest
from types import SimpleNamespace

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.dependencies import get_current_user
from app.db.dependencies import get_db
from app.main import app


engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)


def create_test_schema():
    with engine.begin() as connection:
        connection.execute(text("PRAGMA foreign_keys = ON"))
        connection.execute(text("""
            CREATE TABLE tasks (
                task_id INTEGER PRIMARY KEY,
                user_id INTEGER NOT NULL,
                category_id INTEGER,
                title VARCHAR(200) NOT NULL,
                description TEXT,
                priority VARCHAR(20) DEFAULT 'medium',
                status VARCHAR(20) DEFAULT 'pending',
                start_date DATETIME,
                due_date DATETIME,
                is_recurring INTEGER DEFAULT 0,
                recurrence_id INTEGER,
                occurrence_date DATE,
                completed_at DATETIME,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """))
        connection.execute(text("""
            CREATE TABLE task_recurrence (
                recurrence_id INTEGER PRIMARY KEY,
                task_id INTEGER NOT NULL UNIQUE,
                recurrence_type VARCHAR(20) NOT NULL,
                interval_value INTEGER DEFAULT 1,
                selected_days JSON,
                start_date DATE NOT NULL,
                end_date DATE,
                next_occurrence DATETIME,
                is_active INTEGER DEFAULT 1,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(task_id) REFERENCES tasks(task_id) ON DELETE CASCADE
            )
        """))
        connection.execute(text("""
            INSERT INTO tasks
                (task_id, user_id, title, is_recurring)
            VALUES
                (101, 1, 'Owned task', 0),
                (202, 2, 'Private task', 0)
        """))


create_test_schema()


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


def override_current_user():
    return SimpleNamespace(user_id=1)


app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_current_user


class TaskRecurrenceApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)

    def setUp(self):
        with engine.begin() as connection:
            connection.execute(text("DELETE FROM task_recurrence"))
            connection.execute(text("UPDATE tasks SET is_recurring = 0"))

    def test_create_get_and_deactivate_recurrence(self):
        create = self.client.post(
            "/api/v1/tasks/101/recurrence",
            json={
                "recurrence_type": "weekly",
                "interval_value": 2,
                "selected_days": [0, 2],
                "start_date": "2026-12-28",
                "end_date": "2027-01-31",
            },
        )
        self.assertEqual(create.status_code, 201)
        body = create.json()
        self.assertTrue(body["is_active"])
        self.assertEqual(body["selected_days"], [0, 2])

        retrieve = self.client.get("/api/v1/tasks/101/recurrence")
        self.assertEqual(retrieve.status_code, 200)
        recurrence_id = retrieve.json()["recurrence_id"]

        deactivate = self.client.patch(
            f"/api/v1/tasks/recurrences/{recurrence_id}/deactivate"
        )
        self.assertEqual(deactivate.status_code, 200)
        self.assertFalse(deactivate.json()["is_active"])

    def test_cross_user_recurrence_access_is_not_allowed(self):
        create = self.client.post(
            "/api/v1/tasks/202/recurrence",
            json={
                "recurrence_type": "daily",
                "interval_value": 1,
                "start_date": "2026-12-28",
            },
        )
        self.assertEqual(create.status_code, 404)

        retrieve = self.client.get("/api/v1/tasks/202/recurrence")
        self.assertEqual(retrieve.status_code, 404)


if __name__ == "__main__":
    unittest.main(verbosity=2)
