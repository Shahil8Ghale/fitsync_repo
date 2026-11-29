import time
from datetime import datetime, timedelta
from typing import Dict, Optional
from data_repository.calendar_event import CalendarEvent
from routine_generator.routine_template import RoutineTemplate
from schedule_service.workout_session import WorkoutSession


class ScheduleManager:
    """
    Domain class matching A2/A3 UML Class Diagram (owned by ScheduleService).
    Implements the core use case: 'Schedule Workout Routine Without Conflicts' (FR-2).
    """

    DAY_START_HOUR = 6
    DAY_END_HOUR = 22

    def __init__(self, repository):
        self._repository = repository

    def _find_conflict(
        self, proposed_start: datetime, duration_minutes: int
    ) -> Optional[CalendarEvent]:
        """
        Loops over CalendarEvent records for the requested day (matching the A3
        Process View loop fragment) and checks existing workout sessions for overlaps.
        """
        proposed_end = proposed_start + timedelta(minutes=duration_minutes)
        events = self._repository.get_events_for_date(proposed_start.date())

        for event in events:
            event_start = event.getStartTime()
            event_end = event.getEndTime()
            if proposed_start < event_end and proposed_end > event_start:
                return event

        existing_sessions = self._repository.get_workout_sessions_for_date(
            proposed_start.date()
        )
        for session in existing_sessions:
            if proposed_start < session.endTime and proposed_end > session.scheduledTime:
                return CalendarEvent(
                    title=f"Workout: {session.template_name}",
                    startTime=session.scheduledTime,
                    endTime=session.endTime,
                )

        return None

    def _find_nearest_available_slot(
        self, requested_dt: datetime, duration_minutes: int
    ) -> Optional[datetime]:
        """Finds the nearest conflict-free slot on the requested day or adjacent days."""
        for day_offset in range(0, 4):
            candidate_day = requested_dt.date() + timedelta(days=day_offset)
            start_hour = requested_dt.hour if day_offset == 0 else self.DAY_START_HOUR
            start_min = 0 if requested_dt.minute < 30 else 30
            if day_offset > 0:
                start_min = 0

            candidate = datetime(
                candidate_day.year,
                candidate_day.month,
                candidate_day.day,
                max(self.DAY_START_HOUR, start_hour),
                start_min,
            )
            day_limit = datetime(
                candidate_day.year,
                candidate_day.month,
                candidate_day.day,
                self.DAY_END_HOUR,
                0,
            )

            while candidate + timedelta(minutes=duration_minutes) <= day_limit:
                if candidate != requested_dt and self._find_conflict(candidate, duration_minutes) is None:
                    return candidate
                candidate += timedelta(minutes=30)

        return None

    def scheduleRoutine(self, template: RoutineTemplate, date: datetime) -> Dict:
        """
        Core Use Case operation matching A2/A3 Class & Sequence Diagrams.
        Verifies conflicts, saves WorkoutSession if clear, or returns an exception-flow
        response with a suggested alternate time if a conflict is detected.
        """
        t0 = time.perf_counter()
        conflict = self._find_conflict(date, template.duration_minutes)

        if conflict is not None:
            suggested_slot = self._find_nearest_available_slot(
                date, template.duration_minutes
            )
            elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)
            return {
                "success": False,
                "conflict_event": conflict,
                "suggested_time": suggested_slot,
                "elapsed_ms": elapsed_ms,
                "message": (
                    f"Scheduling conflict detected! '{template.templateName}' "
                    f"({date.strftime('%b %d, %I:%M %p')}) overlaps with "
                    f"'{conflict.title}' "
                    f"({conflict.getStartTime().strftime('%I:%M %p')} – "
                    f"{conflict.getEndTime().strftime('%I:%M %p')})."
                ),
            }

        session = WorkoutSession.create(
            date=date,
            template_name=template.templateName,
            duration_minutes=template.duration_minutes,
        )
        session_id = self._repository.save_workout_session(session)
        elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)

        return {
            "success": True,
            "session_id": session_id,
            "session": session,
            "elapsed_ms": elapsed_ms,
            "message": (
                f"Workout scheduled! '{template.templateName}' saved for "
                f"{date.strftime('%A, %b %d at %I:%M %p')} "
                f"({template.duration_minutes} min) with no scheduling conflicts."
            ),
        }
