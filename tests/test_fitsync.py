import os
import shutil
import tempfile
import unittest
from datetime import datetime

from data_repository import CalendarEvent, DataRepository, User
from external_gateway import ExternalCalendarGateway
from routine_generator import Exercise, RoutineTemplate, get_default_templates
from schedule_service import ScheduleManager, WorkoutSession


class TestFitSyncPrototype(unittest.TestCase):
    """Automated unit test suite for the FitSync prototype (CS 2450 Final Report)."""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp(prefix="fitsync_test_")
        self.db_path = os.path.join(self.temp_dir, "test_fitsync.db")
        self.repo = DataRepository(db_path=self.db_path)
        self.manager = ScheduleManager(self.repo)
        self.gateway = ExternalCalendarGateway()
        self.templates = get_default_templates()
        # Use a fixed future date so seeded "today/tomorrow" demo events never interfere
        self.test_day = datetime(2026, 12, 28, 0, 0)

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_calendar_event_duration_and_getters(self):
        """UT-1 (FR-1): CalendarEvent returns accurate start/end times and duration in minutes."""
        start = self.test_day.replace(hour=9, minute=0)
        end = self.test_day.replace(hour=10, minute=15)
        event = CalendarEvent("CS 2450 Lecture", start, end)

        self.assertEqual(event.title, "CS 2450 Lecture")
        self.assertEqual(event.getStartTime(), start)
        self.assertEqual(event.getEndTime(), end)
        self.assertEqual(event.getDuration(), 75)

    def test_schedule_routine_main_flow_no_conflict(self):
        """UT-2 (FR-2): Scheduling during an open slot saves WorkoutSession and succeeds."""
        template = self.templates["3-Day Full Body Split"]
        open_slot = self.test_day.replace(hour=17, minute=0)

        result = self.manager.scheduleRoutine(template, open_slot)

        self.assertTrue(result["success"])
        self.assertIsNotNone(result["session_id"])
        saved_sessions = self.repo.get_workout_sessions_for_date(open_slot.date())
        self.assertEqual(len(saved_sessions), 1)
        self.assertEqual(saved_sessions[0].template_name, "3-Day Full Body Split")

    def test_schedule_routine_conflict_and_alternate_suggestion(self):
        """UT-3 (FR-2): Overlapping commitment blocks save and suggests nearest open slot."""
        busy_start = self.test_day.replace(hour=9, minute=0)
        busy_end = self.test_day.replace(hour=10, minute=15)
        self.repo.add_event(CalendarEvent("Software Engineering", busy_start, busy_end))

        template = self.templates["3-Day Full Body Split"]
        conflict_time = self.test_day.replace(hour=9, minute=30)

        result = self.manager.scheduleRoutine(template, conflict_time)

        self.assertFalse(result["success"])
        self.assertEqual(result["conflict_event"].title, "Software Engineering")
        self.assertIsNotNone(result["suggested_time"])
        self.assertGreaterEqual(result["suggested_time"], busy_end)
        # Ensure nothing was saved to the database on conflict
        self.assertEqual(len(self.repo.get_workout_sessions_for_date(self.test_day.date())), 0)

    def test_schedule_routine_back_to_back_boundary_allowed(self):
        """UT-4 (FR-2 Edge Case): Back-to-back workout starting when a class ends is allowed."""
        class_start = self.test_day.replace(hour=9, minute=0)
        class_end = self.test_day.replace(hour=10, minute=15)
        self.repo.add_event(CalendarEvent("Morning Class", class_start, class_end))

        template = self.templates["Express Student Workout"]
        result = self.manager.scheduleRoutine(template, class_end)

        self.assertTrue(result["success"])

    def test_schedule_routine_prevents_double_booked_workout(self):
        """UT-5 (FR-2 Edge Case): Prevents scheduling a second workout overlapping an existing one."""
        template = self.templates["3-Day Full Body Split"]
        first_slot = self.test_day.replace(hour=18, minute=0)
        second_slot = self.test_day.replace(hour=18, minute=30)

        first_result = self.manager.scheduleRoutine(template, first_slot)
        second_result = self.manager.scheduleRoutine(template, second_slot)

        self.assertTrue(first_result["success"])
        self.assertFalse(second_result["success"])
        self.assertIn("Workout:", second_result["conflict_event"].title)

    def test_routine_template_covers_five_muscle_groups_and_generates_plan(self):
        """UT-6 (FR-3): Default templates target all 5 primary muscle groups and build a 3-day plan."""
        expected_groups = {"Chest", "Back", "Legs", "Shoulders/Arms", "Core"}
        for tpl in self.templates.values():
            self.assertEqual(set(tpl.get_muscle_groups()), expected_groups)

        plan = self.templates["3-Day Full Body Split"].generateWeeklyPlan(
            self.test_day.replace(hour=17, minute=0)
        )
        self.assertEqual(len(plan), 3)
        self.assertTrue(all(isinstance(s, WorkoutSession) for s in plan))

    def test_workout_session_mark_completed_and_persist(self):
        """UT-7 (FR-4): Marking a WorkoutSession completed updates object state and SQLite row."""
        template = self.templates["Balanced Strength Circuit"]
        slot = self.test_day.replace(hour=16, minute=0)
        result = self.manager.scheduleRoutine(template, slot)

        session = result["session"]
        self.assertFalse(session.isCompleted)
        session.markCompleted()
        self.assertTrue(session.isCompleted)

        self.repo.mark_session_completed(result["session_id"])
        stored = self.repo.get_workout_sessions_for_date(slot.date())[0]
        self.assertTrue(stored.isCompleted)

    def test_ics_import_valid_and_empty_input(self):
        """UT-8 (FR-1.5): User.importCalendar parses valid .ics VEVENTs and safely handles empty text."""
        user = User("Shahil Ghale", "shahil@fitsync.edu")
        sample_ics = (
            "BEGIN:VCALENDAR\n"
            "BEGIN:VEVENT\n"
            "SUMMARY:Database Lecture\n"
            "DTSTART:20261228T130000\n"
            "DTEND:20261228T140000\n"
            "END:VEVENT\n"
            "END:VCALENDAR\n"
        )

        parsed = user.importCalendar(self.gateway, sample_ics)
        self.assertEqual(len(parsed), 1)
        self.assertEqual(parsed[0].title, "Database Lecture")
        self.assertEqual(parsed[0].getDuration(), 60)

        # Edge case: invalid/empty .ics returns an empty list without crashing
        self.assertEqual(user.importCalendar(self.gateway, ""), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
