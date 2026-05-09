"""Test suite for activity logging."""
import pytest
from fastapi.testclient import TestClient
from app.main import app


client = TestClient(app)


@pytest.fixture
def auth_token():
    """Create a test user and return auth token."""
    response = client.post(
        "/api/auth/register",
        json={
            "email": "activity@example.com",
            "full_name": "Activity Test User",
            "password": "TestPassword123!"
        }
    )
    return response.json()["access_token"]


class TestActivityLogging:
    """Tests for activity logging."""

    def test_get_activity_logs(self, auth_token):
        """Test fetching activity logs."""
        response = client.get(
            "/api/activity-logs",
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_get_activity_summary(self, auth_token):
        """Test getting activity summary."""
        response = client.get(
            "/api/activity-logs/summary",
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        summary = response.json()
        assert "period_days" in summary
        assert "summary" in summary
        assert "total_activities" in summary

    def test_activity_filters(self, auth_token):
        """Test activity log filtering."""
        # Create a calendar to generate activity
        client.post(
            "/api/calendars",
            headers={"Authorization": f"Bearer {auth_token}"},
            json={
                "name": "Activity Test Cal",
                "color": "#3B82F6",
                "is_public": False
            }
        )

        # Get logs with action filter
        response = client.get(
            "/api/activity-logs?action=create&entity_type=calendar",
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200

    def test_unauthorized_activity_access(self):
        """Test unauthorized activity access."""
        response = client.get(
            "/api/activity-logs",
            headers={"Authorization": "Bearer invalid_token"}
        )
        assert response.status_code == 401
