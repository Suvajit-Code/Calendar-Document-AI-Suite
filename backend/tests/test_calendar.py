"""Test suite for calendar endpoints."""
import pytest
from fastapi.testclient import TestClient
from datetime import datetime, timedelta
from app.main import app


client = TestClient(app)


@pytest.fixture
def auth_token():
    """Create a test user and return auth token."""
    response = client.post(
        "/api/auth/register",
        json={
            "email": "calendar@example.com",
            "full_name": "Calendar Test User",
            "password": "TestPassword123!"
        }
    )
    return response.json()["access_token"]


class TestCalendarEndpoints:
    """Tests for calendar endpoints."""

    def test_create_calendar(self, auth_token):
        """Test calendar creation."""
        response = client.post(
            "/api/calendars",
            headers={"Authorization": f"Bearer {auth_token}"},
            json={
                "name": "Work Calendar",
                "description": "My work schedule",
                "color": "#3B82F6",
                "is_public": False
            }
        )
        assert response.status_code == 200
        assert response.json()["name"] == "Work Calendar"
        assert response.json()["color"] == "#3B82F6"

    def test_get_calendars(self, auth_token):
        """Test fetching user calendars."""
        # Create a calendar first
        client.post(
            "/api/calendars",
            headers={"Authorization": f"Bearer {auth_token}"},
            json={
                "name": "Test Calendar",
                "description": "Test",
                "color": "#10B981",
                "is_public": False
            }
        )

        # Get calendars
        response = client.get(
            "/api/calendars",
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        assert isinstance(response.json(), list)
        assert len(response.json()) > 0

    def test_update_calendar(self, auth_token):
        """Test calendar update."""
        # Create calendar
        create_response = client.post(
            "/api/calendars",
            headers={"Authorization": f"Bearer {auth_token}"},
            json={
                "name": "Original Name",
                "color": "#3B82F6",
                "is_public": False
            }
        )
        calendar_id = create_response.json()["id"]

        # Update calendar
        response = client.put(
            f"/api/calendars/{calendar_id}",
            headers={"Authorization": f"Bearer {auth_token}"},
            json={
                "name": "Updated Name",
                "color": "#EF4444"
            }
        )
        assert response.status_code == 200
        assert response.json()["name"] == "Updated Name"
        assert response.json()["color"] == "#EF4444"

    def test_delete_calendar(self, auth_token):
        """Test calendar deletion."""
        # Create calendar
        create_response = client.post(
            "/api/calendars",
            headers={"Authorization": f"Bearer {auth_token}"},
            json={
                "name": "Delete Test",
                "color": "#3B82F6",
                "is_public": False
            }
        )
        calendar_id = create_response.json()["id"]

        # Delete calendar
        response = client.delete(
            f"/api/calendars/{calendar_id}",
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200

    def test_unauthorized_access(self):
        """Test unauthorized calendar access."""
        response = client.get(
            "/api/calendars",
            headers={"Authorization": "Bearer invalid_token"}
        )
        assert response.status_code == 401


class TestEventEndpoints:
    """Tests for event endpoints."""

    def test_create_event(self, auth_token):
        """Test event creation."""
        # Create calendar first
        cal_response = client.post(
            "/api/calendars",
            headers={"Authorization": f"Bearer {auth_token}"},
            json={
                "name": "Event Test Calendar",
                "color": "#3B82F6",
                "is_public": False
            }
        )
        calendar_id = cal_response.json()["id"]

        # Create event
        start_time = datetime.now() + timedelta(days=1)
        end_time = start_time + timedelta(hours=1)

        response = client.post(
            f"/api/calendars/{calendar_id}/events",
            headers={"Authorization": f"Bearer {auth_token}"},
            json={
                "title": "Team Meeting",
                "description": "Quarterly sync",
                "event_type": "meeting",
                "start_time": start_time.isoformat(),
                "end_time": end_time.isoformat(),
                "location": "Conference Room A",
                "is_all_day": False,
                "reminder_minutes": 15
            }
        )
        assert response.status_code == 200
        assert response.json()["title"] == "Team Meeting"
        assert response.json()["event_type"] == "meeting"

    def test_get_events(self, auth_token):
        """Test fetching events."""
        # Create calendar and event
        cal_response = client.post(
            "/api/calendars",
            headers={"Authorization": f"Bearer {auth_token}"},
            json={
                "name": "Get Events Calendar",
                "color": "#3B82F6",
                "is_public": False
            }
        )
        calendar_id = cal_response.json()["id"]

        start_time = datetime.now() + timedelta(days=1)
        end_time = start_time + timedelta(hours=1)

        client.post(
            f"/api/calendars/{calendar_id}/events",
            headers={"Authorization": f"Bearer {auth_token}"},
            json={
                "title": "Test Event",
                "event_type": "task",
                "start_time": start_time.isoformat(),
                "end_time": end_time.isoformat(),
                "is_all_day": False
            }
        )

        # Get events
        response = client.get(
            f"/api/calendars/{calendar_id}/events",
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_update_event(self, auth_token):
        """Test event update."""
        # Setup: Create calendar and event
        cal_response = client.post(
            "/api/calendars",
            headers={"Authorization": f"Bearer {auth_token}"},
            json={"name": "Update Event Cal", "color": "#3B82F6", "is_public": False}
        )
        calendar_id = cal_response.json()["id"]

        start_time = datetime.now() + timedelta(days=1)
        end_time = start_time + timedelta(hours=1)

        event_response = client.post(
            f"/api/calendars/{calendar_id}/events",
            headers={"Authorization": f"Bearer {auth_token}"},
            json={
                "title": "Original Title",
                "event_type": "meeting",
                "start_time": start_time.isoformat(),
                "end_time": end_time.isoformat(),
                "is_all_day": False
            }
        )
        event_id = event_response.json()["id"]

        # Update event
        response = client.put(
            f"/api/calendars/{calendar_id}/events/{event_id}",
            headers={"Authorization": f"Bearer {auth_token}"},
            json={
                "title": "Updated Title",
                "status": "completed"
            }
        )
        assert response.status_code == 200
        assert response.json()["title"] == "Updated Title"

    def test_delete_event(self, auth_token):
        """Test event deletion."""
        # Create calendar and event
        cal_response = client.post(
            "/api/calendars",
            headers={"Authorization": f"Bearer {auth_token}"},
            json={"name": "Delete Event Cal", "color": "#3B82F6", "is_public": False}
        )
        calendar_id = cal_response.json()["id"]

        start_time = datetime.now() + timedelta(days=1)
        event_response = client.post(
            f"/api/calendars/{calendar_id}/events",
            headers={"Authorization": f"Bearer {auth_token}"},
            json={
                "title": "Event to Delete",
                "event_type": "task",
                "start_time": start_time.isoformat(),
                "end_time": (start_time + timedelta(hours=1)).isoformat(),
                "is_all_day": False
            }
        )
        event_id = event_response.json()["id"]

        # Delete event
        response = client.delete(
            f"/api/calendars/{calendar_id}/events/{event_id}",
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
