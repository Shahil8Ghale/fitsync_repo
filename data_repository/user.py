from typing import List
from data_repository.calendar_event import CalendarEvent


class User:
    """Domain class matching A2/A3 UML Class Diagram (owned by DataRepository)."""

    def __init__(self, name: str, email: str):
        self._name = name
        self._email = email

    @property
    def name(self) -> str:
        return self._name

    @property
    def email(self) -> str:
        return self._email

    def importCalendar(self, gateway, ics_content: str) -> List[CalendarEvent]:
        """Imports external calendar events via ExternalCalendarGateway (FR-1.5)."""
        return gateway.parse_ics_events(ics_content)
