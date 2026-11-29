import sqlite3
from datetime import date, datetime, timedelta
from typing import List
from data_repository.calendar_event import CalendarEvent
from schedule_service.workout_session import WorkoutSession


class DataRepository:
    """Handles SQLite persistence for calendar events and workout sessions."""

    def __init__(self, db_path: str = "fitsync.db"):
        self._db_path = db_path
        self._init_db()
        self._seed_demo_events_if_empty()

    def _connect(self):
        return sqlite3.connect(self._db_path)

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                '''
                CREATE TABLE IF NOT EXISTS calendar_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    start_time TEXT NOT NULL,
                    end_time TEXT NOT NULL
                )
                '''
            )
            conn.execute(
                '''
                CREATE TABLE IF NOT EXISTS workout_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    template_name TEXT NOT NULL,
                    scheduled_time TEXT NOT NULL,
                    duration_minutes INTEGER NOT NULL,
                    is_completed INTEGER NOT NULL DEFAULT 0
                )
                '''
            )
            conn.commit()

    def _seed_demo_events_if_empty(self) -> None:
        with self._connect() as conn:
            count = conn.execute("SELECT COUNT(*) FROM calendar_events").fetchone()[0]
            if count > 0:
                return

            today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
            tomorrow = today + timedelta(days=1)

            sample_events = [
                ("CS 2450 Software Engineering", today.replace(hour=9, minute=0), today.replace(hour=10, minute=15)),
                ("Algorithms Lab", today.replace(hour=11, minute=0), today.replace(hour=12, minute=0)),
                ("Campus Work Shift", today.replace(hour=14, minute=0), today.replace(hour=16, minute=0)),
                ("Calculus II Lecture", tomorrow.replace(hour=10, minute=0), tomorrow.replace(hour=11, minute=15)),
                ("Study Group", tomorrow.replace(hour=13, minute=30), tomorrow.replace(hour=15, minute=0)),
            ]
            for title, start_dt, end_dt in sample_events:
                conn.execute(
                    "INSERT INTO calendar_events (title, start_time, end_time) VALUES (?, ?, ?)",
                    (title, start_dt.isoformat(), end_dt.isoformat()),
                )
            conn.commit()

    def add_event(self, event: CalendarEvent) -> int:
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT INTO calendar_events (title, start_time, end_time) VALUES (?, ?, ?)",
                (event.title, event.getStartTime().isoformat(), event.getEndTime().isoformat()),
            )
            conn.commit()
            return cursor.lastrowid

    def delete_event(self, event_id: int) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM calendar_events WHERE id = ?", (event_id,))
            conn.commit()

    def get_all_events(self) -> List[CalendarEvent]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT id, title, start_time, end_time FROM calendar_events ORDER BY start_time ASC"
            ).fetchall()
        return [
            CalendarEvent(
                title=row[1],
                startTime=datetime.fromisoformat(row[2]),
                endTime=datetime.fromisoformat(row[3]),
                event_id=row[0],
            )
            for row in rows
        ]

    def get_events_for_date(self, target_date: date) -> List[CalendarEvent]:
        """
        Queries only CalendarEvent records on the requested date (A3 NFR-1 design),
        avoiding full calendar history scans during conflict detection.
        """
        day_prefix = target_date.isoformat()
        with self._connect() as conn:
            rows = conn.execute(
                '''
                SELECT id, title, start_time, end_time
                FROM calendar_events
                WHERE start_time LIKE ?
                ORDER BY start_time ASC
                ''',
                (f"{day_prefix}%",),
            ).fetchall()
        return [
            CalendarEvent(
                title=row[1],
                startTime=datetime.fromisoformat(row[2]),
                endTime=datetime.fromisoformat(row[3]),
                event_id=row[0],
            )
            for row in rows
        ]

    def save_workout_session(self, session: WorkoutSession) -> int:
        with self._connect() as conn:
            cursor = conn.execute(
                '''
                INSERT INTO workout_sessions (template_name, scheduled_time, duration_minutes, is_completed)
                VALUES (?, ?, ?, ?)
                ''',
                (
                    session.template_name,
                    session.scheduledTime.isoformat(),
                    session.duration_minutes,
                    1 if session.isCompleted else 0,
                ),
            )
            conn.commit()
            return cursor.lastrowid

    def get_all_workout_sessions(self) -> List[WorkoutSession]:
        with self._connect() as conn:
            rows = conn.execute(
                '''
                SELECT id, template_name, scheduled_time, duration_minutes, is_completed
                FROM workout_sessions
                ORDER BY scheduled_time ASC
                '''
            ).fetchall()
        return [
            WorkoutSession(
                scheduledTime=datetime.fromisoformat(row[2]),
                isCompleted=bool(row[4]),
                template_name=row[1],
                duration_minutes=row[3],
                session_id=row[0],
            )
            for row in rows
        ]

    def get_workout_sessions_for_date(self, target_date: date) -> List[WorkoutSession]:
        day_prefix = target_date.isoformat()
        with self._connect() as conn:
            rows = conn.execute(
                '''
                SELECT id, template_name, scheduled_time, duration_minutes, is_completed
                FROM workout_sessions
                WHERE scheduled_time LIKE ?
                ORDER BY scheduled_time ASC
                ''',
                (f"{day_prefix}%",),
            ).fetchall()
        return [
            WorkoutSession(
                scheduledTime=datetime.fromisoformat(row[2]),
                isCompleted=bool(row[4]),
                template_name=row[1],
                duration_minutes=row[3],
                session_id=row[0],
            )
            for row in rows
        ]

    def mark_session_completed(self, session_id: int) -> None:
        with self._connect() as conn:
            conn.execute(
                "UPDATE workout_sessions SET is_completed = 1 WHERE id = ?",
                (session_id,),
            )
            conn.commit()

    def delete_workout_session(self, session_id: int) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM workout_sessions WHERE id = ?", (session_id,))
            conn.commit()
