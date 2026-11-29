from datetime import datetime
from typing import Optional


class CalendarEvent:
    """Domain class matching A2/A3 UML Class Diagram (owned by DataRepository)."""

    def __init__(
        self,
        title: str,
        startTime: datetime,
        endTime: datetime,
        event_id: Optional[int] = None,
    ):
        self._id = event_id
        self._title = title
        self._startTime = startTime
        self._endTime = endTime

    def getDuration(self) -> int:
        """Returns event duration in whole minutes."""
        delta = self._endTime - self._startTime
        return int(delta.total_seconds() // 60)

    def getStartTime(self) -> datetime:
        return self._startTime

    def getEndTime(self) -> datetime:
        return self._endTime

    @property
    def title(self) -> str:
        return self._title

    @property
    def id(self) -> Optional[int]:
        return self._id
