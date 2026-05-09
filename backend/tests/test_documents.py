"""Test suite for document endpoints."""
import pytest
from fastapi.testclient import TestClient
from app.main import app
import io


client = TestClient(app)


@pytest.fixture
def auth_token():
    """Create a test user and return auth token."""
    response = client.post(
        "/api/auth/register",
        json={
            "email": "documents@example.com",
            "full_name": "Documents Test User",
            "password": "TestPassword123!"
        }
    )
    return response.json()["access_token"]


class TestDocumentEndpoints:
    """Tests for document endpoints."""

    def test_upload_document(self, auth_token):
        """Test document upload."""
        # Create a test file
        file_content = b"This is a test document for analysis."
        files = {"file": ("test.txt", io.BytesIO(file_content), "text/plain")}

        response = client.post(
            "/api/documents/upload",
            headers={"Authorization": f"Bearer {auth_token}"},
            files=files,
            data={
                "title": "Test Document",
                "description": "A test document",
                "is_encrypted": True
            }
        )
        assert response.status_code == 200
        assert response.json()["title"] == "Test Document"
        assert response.json()["file_type"] == "txt"

    def test_get_documents(self, auth_token):
        """Test fetching documents."""
        # Upload a document first
        file_content = b"Sample content for testing."
        files = {"file": ("sample.txt", io.BytesIO(file_content), "text/plain")}

        client.post(
            "/api/documents/upload",
            headers={"Authorization": f"Bearer {auth_token}"},
            files=files,
            data={"title": "Sample Doc", "is_encrypted": True}
        )

        # Get documents
        response = client.get(
            "/api/documents",
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        assert isinstance(response.json(), list)
        assert len(response.json()) > 0

    def test_get_document_details(self, auth_token):
        """Test getting document details."""
        # Upload document
        file_content = b"Detailed test content."
        files = {"file": ("detail.txt", io.BytesIO(file_content), "text/plain")}

        upload_response = client.post(
            "/api/documents/upload",
            headers={"Authorization": f"Bearer {auth_token}"},
            files=files,
            data={"title": "Detail Test", "is_encrypted": True}
        )
        doc_id = upload_response.json()["id"]

        # Get document details
        response = client.get(
            f"/api/documents/{doc_id}",
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        assert response.json()["id"] == doc_id
        assert response.json()["title"] == "Detail Test"

    def test_update_document(self, auth_token):
        """Test document update."""
        # Upload document
        file_content = b"Update test content."
        files = {"file": ("update.txt", io.BytesIO(file_content), "text/plain")}

        upload_response = client.post(
            "/api/documents/upload",
            headers={"Authorization": f"Bearer {auth_token}"},
            files=files,
            data={"title": "Original Title", "is_encrypted": True}
        )
        doc_id = upload_response.json()["id"]

        # Update document
        response = client.put(
            f"/api/documents/{doc_id}",
            headers={"Authorization": f"Bearer {auth_token}"},
            json={
                "title": "Updated Title",
                "description": "Updated description",
                "is_public": True
            }
        )
        assert response.status_code == 200
        assert response.json()["title"] == "Updated Title"
        assert response.json()["is_public"] == True

    def test_delete_document(self, auth_token):
        """Test document deletion."""
        # Upload document
        file_content = b"Delete test content."
        files = {"file": ("delete.txt", io.BytesIO(file_content), "text/plain")}

        upload_response = client.post(
            "/api/documents/upload",
            headers={"Authorization": f"Bearer {auth_token}"},
            files=files,
            data={"title": "Delete Test", "is_encrypted": True}
        )
        doc_id = upload_response.json()["id"]

        # Delete document
        response = client.delete(
            f"/api/documents/{doc_id}",
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200

    def test_share_document(self, auth_token):
        """Test document sharing."""
        # Upload document
        file_content = b"Share test content."
        files = {"file": ("share.txt", io.BytesIO(file_content), "text/plain")}

        upload_response = client.post(
            "/api/documents/upload",
            headers={"Authorization": f"Bearer {auth_token}"},
            files=files,
            data={"title": "Share Test", "is_encrypted": True}
        )
        doc_id = upload_response.json()["id"]

        # Share document
        response = client.post(
            f"/api/documents/{doc_id}/share",
            headers={"Authorization": f"Bearer {auth_token}"},
            json={
                "shared_with": "user@example.com",
                "access_type": "view"
            }
        )
        assert response.status_code == 200
        assert "share_link" in response.json()

    def test_unauthorized_document_access(self):
        """Test unauthorized document access."""
        response = client.get(
            "/api/documents",
            headers={"Authorization": "Bearer invalid_token"}
        )
        assert response.status_code == 401
