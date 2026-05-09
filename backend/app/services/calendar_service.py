"""Services for calendar and event management."""
from datetime import datetime, timedelta
from typing import List, Optional
from dateutil import rrule
import logging

logger = logging.getLogger(__name__)


class CalendarService:
    """Service for calendar operations."""

    @staticmethod
    def create_recurring_instances(
        event_dict: dict,
        recurrence_rule: str,
        recurrence_end: Optional[datetime] = None,
        max_instances: int = 100
    ) -> List[dict]:
        """Create recurring event instances."""
        try:
            start = event_dict['start_time']
            
            # Parse RRULE
            rrule_obj = rrule.rrulestr(recurrence_rule, dtstart=start)
            if recurrence_end:
                rrule_obj = rrule.rrulestr(
                    recurrence_rule,
                    dtstart=start,
                    until=recurrence_end
                )

            instances = []
            duration = event_dict.get('end_time') - event_dict.get('start_time')

            for occurrence in rrule_obj:
                if len(instances) >= max_instances:
                    break

                instance = event_dict.copy()
                instance['start_time'] = occurrence
                instance['end_time'] = occurrence + duration
                instance['parent_event_id'] = event_dict.get('id')
                instances.append(instance)

            return instances
        except Exception as e:
            logger.error(f"Error creating recurring instances: {e}")
            return [event_dict]

    @staticmethod
    def get_available_slots(
        calendar_events: List[dict],
        start_date: datetime,
        end_date: datetime,
        duration_minutes: int = 60,
        business_hours_only: bool = False
    ) -> List[tuple]:
        """Find available time slots in calendar."""
        available_slots = []
        current_time = start_date

        while current_time < end_date:
            if business_hours_only:
                if current_time.hour < 9 or current_time.hour > 17:
                    current_time += timedelta(minutes=30)
                    continue

            # Check if slot conflicts with existing events
            slot_end = current_time + timedelta(minutes=duration_minutes)
            is_available = True

            for event in calendar_events:
                event_start = event.get('start_time')
                event_end = event.get('end_time')
                if event_start and event_end:
                    if not (slot_end <= event_start or current_time >= event_end):
                        is_available = False
                        break

            if is_available:
                available_slots.append((current_time, slot_end))

            current_time += timedelta(minutes=30)

        return available_slots

    @staticmethod
    def suggest_meeting_time(
        participants_calendars: dict,
        duration_minutes: int = 60,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> Optional[tuple]:
        """Suggest best meeting time for multiple participants."""
        if not start_date:
            start_date = datetime.now()
        if not end_date:
            end_date = start_date + timedelta(days=7)

        # Get available slots for each participant
        all_available_slots = None

        for participant_id, events in participants_calendars.items():
            slots = CalendarService.get_available_slots(
                events,
                start_date,
                end_date,
                duration_minutes
            )

            if all_available_slots is None:
                all_available_slots = set(slots)
            else:
                all_available_slots = all_available_slots.intersection(set(slots))

        if all_available_slots:
            return sorted(list(all_available_slots))[0]
        return None

    @staticmethod
    def detect_conflicts(events: List[dict]) -> List[tuple]:
        """Detect conflicting events."""
        conflicts = []
        for i, event1 in enumerate(events):
            for event2 in events[i + 1:]:
                start1 = event1.get('start_time')
                end1 = event1.get('end_time')
                start2 = event2.get('start_time')
                end2 = event2.get('end_time')

                if start1 and end1 and start2 and end2:
                    if not (end1 <= start2 or start1 >= end2):
                        conflicts.append((event1.get('id'), event2.get('id')))

        return conflicts


class DocumentService:
    """Service for document operations."""

    @staticmethod
    def generate_share_link(document_id: str, expiration_hours: int = 24) -> dict:
        """Generate shareable link for document."""
        import secrets
        import hashlib

        share_token = secrets.token_urlsafe(32)
        expires_at = datetime.utcnow() + timedelta(hours=expiration_hours)

        return {
            "share_link": f"share/{share_token}",
            "token": share_token,
            "expires_at": expires_at
        }

    @staticmethod
    def validate_access(
        document: dict,
        user_id: str,
        access_type: str = "view"
    ) -> bool:
        """Validate user access to document."""
        # Owner has full access
        if document.get('user_id') == user_id:
            return True

        # Check if user is in shared_with list
        shared_with = document.get('shared_with', [])
        if user_id in shared_with:
            return True

        # Public documents can be viewed
        if document.get('is_public') and access_type == "view":
            return True

        return False
