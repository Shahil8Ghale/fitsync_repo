import os
from datetime import datetime
from typing import List
from data_repository.calendar_event import CalendarEvent


class ExternalCalendarGateway:
    """
    Handles external calendar integration (FR-1.5).
    Supports local .ics file parsing in this prototype; live OAuth API sync is a stub.
    """

    def __init__(self):
        # Loaded from environment (.env) rather than hardcoded in source code
        self._api_key = os.getenv("EXTERNAL_CALENDAR_API_KEY", "")

    def _parse_ics_datetime(self, raw_value: str) -> datetime:
        cleaned = raw_value.strip().replace("Z", "")
        if "T" in cleaned:
            return datetime.strptime(cleaned[:15], "%Y%m%dT%H%M%S")
        return datetime.strptime(cleaned[:8], "%Y%m%d")

    def parse_ics_events(self, ics_content: str) -> List[CalendarEvent]:
        """Parses VEVENT entries from an uploaded .ics calendar string."""
        events: List[CalendarEvent] = []
        in_event = False
        summary = "Imported Event"
        start_dt = None
        end_dt = None

        for raw_line in ics_content.splitlines():
            line = raw_line.strip()
            if line == "BEGIN:VEVENT":
                in_event = True
                summary = "Imported Event"
                start_dt = None
                end_dt = None
            elif line == "END:VEVENT" and in_event:
                if start_dt and end_dt and end_dt > start_dt:
                    events.append(CalendarEvent(summary, start_dt, end_dt))
                in_event = False
            elif in_event:
                if line.startswith("SUMMARY:"):
                    summary = line.split(":", 1)[1].strip()
                elif line.startswith("DTSTART"):
                    start_dt = self._parse_ics_datetime(line.split(":", 1)[1])
                elif line.startswith("DTEND"):
                    end_dt = self._parse_ics_datetime(line.split(":", 1)[1])

        return events

    def sync_google_calendar_api(self) -> str:
        """Stub for future asynchronous Google/Apple Calendar API sync."""
        if not self._api_key:
            return "External API sync is stubbed in this prototype (no API key configured)."
        return "External API sync stub ready."
