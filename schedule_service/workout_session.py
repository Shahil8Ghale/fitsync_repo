from datetime import datetime, timedelta
from typing import Optional


class WorkoutSession:
    """Domain class matching A2/A3 UML Class Diagram (owned by ScheduleService)."""

    def __init__(
        self,
        scheduledTime: datetime,
        isCompleted: bool = False,
        template_name: str = "3-Day Full Body Split",
        duration_minutes: int = 60,
        session_id: Optional[int] = None,
    ):
        self._id = session_id
        self._scheduledTime = scheduledTime
        self._isCompleted = isCompleted
        self._template_name = template_name
        self._duration_minutes = duration_minutes

    @classmethod
    def create(
        cls,
        date: datetime,
        template_name: str = "3-Day Full Body Split",
        duration_minutes: int = 60,
    ) -> "WorkoutSession":
        return cls(
            scheduledTime=date,
            isCompleted=False,
            template_name=template_name,
            duration_minutes=duration_minutes,
        )

    def markCompleted(self) -> None:
        self._isCompleted = True

    def reschedule(self, newTime: datetime) -> bool:
        if newTime is None:
            return False
        self._scheduledTime = newTime
        return True

    @property
    def id(self) -> Optional[int]:
        return self._id

    @property
    def scheduledTime(self) -> datetime:
        return self._scheduledTime

    @property
    def endTime(self) -> datetime:
        return self._scheduledTime + timedelta(minutes=self._duration_minutes)

    @property
    def isCompleted(self) -> bool:
        return self._isCompleted

    @property
    def template_name(self) -> str:
        return self._template_name

    @property
    def duration_minutes(self) -> int:
        return self._duration_minutes
