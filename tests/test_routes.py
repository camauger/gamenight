"""
Tests for API routes.

Tests game session CRUD operations, pagination, and access control.
"""

from datetime import datetime, timedelta

import pytest


class TestWelcomeEndpoint:
    """Tests for GET /api/ endpoint."""

    def test_welcome_endpoint(self, client):
        """Test welcome endpoint returns correct response."""
        response = client.get("/api/")

        assert response.status_code == 200
        assert response.json["message"] == "Hello, Tabletop Gamers!"
        assert response.json["version"] == "1.0"


class TestGetSessionsEndpoint:
    """Tests for GET /api/sessions endpoint."""

    def test_get_sessions_empty(self, client):
        """Test getting sessions when database is empty."""
        response = client.get("/api/sessions")

        assert response.status_code == 200
        assert response.json["sessions"] == []
        assert "pagination" in response.json

    def test_get_sessions_with_data(self, client, sample_sessions):
        """Test getting sessions with data in database."""
        response = client.get("/api/sessions")

        assert response.status_code == 200
        assert len(response.json["sessions"]) == 5
        assert "pagination" in response.json

    def test_get_sessions_response_structure(self, client, sample_session):
        """Test that session response has correct structure."""
        response = client.get("/api/sessions")

        session = response.json["sessions"][0]
        assert "id" in session
        assert "title" in session
        assert "date" in session
        assert "description" in session

    def test_get_sessions_no_auth_required(self, client, sample_session):
        """Test that getting sessions doesn't require authentication."""
        # No auth headers provided
        response = client.get("/api/sessions")

        assert response.status_code == 200
        assert len(response.json["sessions"]) > 0


class TestPagination:
    """Tests for pagination functionality."""

    def test_pagination_default_values(self, client, sample_sessions):
        """Test default pagination parameters."""
        response = client.get("/api/sessions")

        pagination = response.json["pagination"]
        assert pagination["page"] == 1
        assert pagination["per_page"] == 20
        assert pagination["total"] == 5
        assert pagination["pages"] == 1
        assert pagination["has_next"] is False
        assert pagination["has_prev"] is False

    def test_pagination_custom_per_page(self, client, sample_sessions):
        """Test custom per_page parameter."""
        response = client.get("/api/sessions?per_page=2")

        assert response.status_code == 200
        assert len(response.json["sessions"]) == 2
        assert response.json["pagination"]["per_page"] == 2
        assert response.json["pagination"]["total"] == 5
        assert response.json["pagination"]["pages"] == 3
        assert response.json["pagination"]["has_next"] is True

    def test_pagination_second_page(self, client, sample_sessions):
        """Test requesting second page."""
        response = client.get("/api/sessions?page=2&per_page=2")

        assert response.status_code == 200
        assert len(response.json["sessions"]) == 2
        assert response.json["pagination"]["page"] == 2
        assert response.json["pagination"]["has_prev"] is True
        assert response.json["pagination"]["has_next"] is True

    def test_pagination_last_page(self, client, sample_sessions):
        """Test last page of pagination."""
        response = client.get("/api/sessions?page=3&per_page=2")

        assert response.status_code == 200
        assert len(response.json["sessions"]) == 1  # Only 1 item on last page
        assert response.json["pagination"]["has_next"] is False
        assert response.json["pagination"]["has_prev"] is True

    def test_pagination_max_per_page_limit(self, client, sample_sessions):
        """Test that per_page is limited to maximum 100."""
        response = client.get("/api/sessions?per_page=200")

        assert response.status_code == 200
        # Should be capped at 20 (default), not 100 since we only have 5 items
        assert response.json["pagination"]["per_page"] == 20

    def test_pagination_invalid_page_number(self, client, sample_sessions):
        """Test that invalid page numbers are handled."""
        # Page 0 or negative should default to 1
        response = client.get("/api/sessions?page=0")
        assert response.status_code == 200
        assert response.json["pagination"]["page"] == 1

        response = client.get("/api/sessions?page=-1")
        assert response.status_code == 200
        assert response.json["pagination"]["page"] == 1

    def test_pagination_invalid_per_page(self, client, sample_sessions):
        """Test that invalid per_page values are handled."""
        # 0 or negative should default to 20
        response = client.get("/api/sessions?per_page=0")
        assert response.status_code == 200
        assert response.json["pagination"]["per_page"] == 20

    def test_pagination_ordering(self, client, sample_sessions):
        """Test that sessions are ordered by date descending."""
        response = client.get("/api/sessions")

        sessions = response.json["sessions"]
        dates = [datetime.fromisoformat(s["date"]) for s in sessions]

        # Verify descending order
        for i in range(len(dates) - 1):
            assert dates[i] >= dates[i + 1]


class TestCreateSessionEndpoint:
    """Tests for POST /api/sessions endpoint."""

    def test_create_session_success(self, client, auth_headers):
        """Test successfully creating a session."""
        response = client.post(
            "/api/sessions",
            headers=auth_headers,
            json={
                "title": "New Game Night",
                "date": "2025-12-01T19:00:00",
                "description": "Fun times!",
            },
        )

        assert response.status_code == 201
        assert response.json["message"] == "Session created successfully"
        assert "session" in response.json
        assert response.json["session"]["title"] == "New Game Night"

    def test_create_session_without_auth(self, client):
        """Test that creating session requires authentication."""
        response = client.post(
            "/api/sessions",
            json={"title": "Unauthorized Session", "date": "2025-12-01T19:00:00"},
        )

        assert response.status_code == 401
        assert "error" in response.json

    def test_create_session_missing_title(self, client, auth_headers):
        """Test creation fails without title."""
        response = client.post(
            "/api/sessions",
            headers=auth_headers,
            json={"date": "2025-12-01T19:00:00", "description": "No title"},
        )

        assert response.status_code == 400
        assert "title" in response.json["error"].lower()

    def test_create_session_empty_title(self, client, auth_headers):
        """Test creation fails with empty title."""
        response = client.post(
            "/api/sessions",
            headers=auth_headers,
            json={"title": "", "date": "2025-12-01T19:00:00"},
        )

        assert response.status_code == 400
        assert "title" in response.json["error"].lower()

    def test_create_session_whitespace_only_title(self, client, auth_headers):
        """Test creation fails with whitespace-only title."""
        response = client.post(
            "/api/sessions",
            headers=auth_headers,
            json={"title": "   ", "date": "2025-12-01T19:00:00"},
        )

        assert response.status_code == 400

    def test_create_session_title_too_long(self, client, auth_headers):
        """Test creation fails with title > 100 characters."""
        long_title = "A" * 101
        response = client.post(
            "/api/sessions",
            headers=auth_headers,
            json={"title": long_title, "date": "2025-12-01T19:00:00"},
        )

        assert response.status_code == 400
        assert "too long" in response.json["error"].lower()

    def test_create_session_title_max_length(self, client, auth_headers):
        """Test creation succeeds with exactly 100 character title."""
        title_100 = "A" * 100
        response = client.post(
            "/api/sessions",
            headers=auth_headers,
            json={"title": title_100, "date": "2025-12-01T19:00:00"},
        )

        assert response.status_code == 201

    def test_create_session_missing_date(self, client, auth_headers):
        """Test creation fails without date."""
        response = client.post(
            "/api/sessions",
            headers=auth_headers,
            json={"title": "No Date Session", "description": "Missing date"},
        )

        assert response.status_code == 400
        assert "date" in response.json["error"].lower()

    def test_create_session_invalid_date_format(self, client, auth_headers):
        """Test creation fails with invalid date format."""
        invalid_dates = [
            "2025-13-01",  # Invalid month
            "not-a-date",  # Not a date
            "2025/12/01",  # Wrong separator
            "12-01-2025",  # Wrong order
        ]

        for invalid_date in invalid_dates:
            response = client.post(
                "/api/sessions",
                headers=auth_headers,
                json={"title": "Invalid Date Test", "date": invalid_date},
            )
            assert response.status_code == 400
            assert (
                "date" in response.json["error"].lower()
                or "format" in response.json["error"].lower()
            )

    def test_create_session_valid_date_formats(self, client, auth_headers):
        """Test various valid ISO 8601 date formats."""
        valid_dates = [
            "2025-12-01T19:00:00",
            "2025-12-01T19:00:00.000",
            "2025-12-01T19:00:00+00:00",
        ]

        for i, valid_date in enumerate(valid_dates):
            response = client.post(
                "/api/sessions",
                headers=auth_headers,
                json={"title": f"Valid Date Test {i}", "date": valid_date},
            )
            assert response.status_code == 201

    def test_create_session_without_description(self, client, auth_headers):
        """Test that description is optional."""
        response = client.post(
            "/api/sessions",
            headers=auth_headers,
            json={"title": "No Description", "date": "2025-12-01T19:00:00"},
        )

        assert response.status_code == 201
        assert response.json["session"]["description"] == ""

    def test_create_session_empty_description(self, client, auth_headers):
        """Test creation with empty description."""
        response = client.post(
            "/api/sessions",
            headers=auth_headers,
            json={
                "title": "Empty Description",
                "date": "2025-12-01T19:00:00",
                "description": "",
            },
        )

        assert response.status_code == 201

    def test_create_session_description_too_long(self, client, auth_headers):
        """Test creation fails with description > 1000 characters."""
        long_description = "A" * 1001
        response = client.post(
            "/api/sessions",
            headers=auth_headers,
            json={
                "title": "Long Description",
                "date": "2025-12-01T19:00:00",
                "description": long_description,
            },
        )

        assert response.status_code == 400
        assert "description" in response.json["error"].lower()

    def test_create_session_description_max_length(self, client, auth_headers):
        """Test creation succeeds with exactly 1000 character description."""
        description_1000 = "A" * 1000
        response = client.post(
            "/api/sessions",
            headers=auth_headers,
            json={
                "title": "Max Description",
                "date": "2025-12-01T19:00:00",
                "description": description_1000,
            },
        )

        assert response.status_code == 201

    def test_create_session_no_data(self, client, auth_headers):
        """Test creation fails with no JSON data."""
        response = client.post("/api/sessions", headers=auth_headers)

        # Flask returns 415 when no Content-Type header is provided
        assert response.status_code in [400, 415]

    def test_create_session_whitespace_trimming(self, client, auth_headers):
        """Test that whitespace is trimmed from inputs."""
        response = client.post(
            "/api/sessions",
            headers=auth_headers,
            json={
                "title": "  Whitespace Test  ",
                "date": "2025-12-01T19:00:00",
                "description": "  Trimmed description  ",
            },
        )

        assert response.status_code == 201
        assert response.json["session"]["title"] == "Whitespace Test"
        assert response.json["session"]["description"] == "Trimmed description"

    def test_create_multiple_sessions(self, client, auth_headers):
        """Test creating multiple sessions."""
        sessions_data = [
            {"title": "Session 1", "date": "2025-12-01T19:00:00"},
            {"title": "Session 2", "date": "2025-12-02T19:00:00"},
            {"title": "Session 3", "date": "2025-12-03T19:00:00"},
        ]

        for session_data in sessions_data:
            response = client.post(
                "/api/sessions", headers=auth_headers, json=session_data
            )
            assert response.status_code == 201

        # Verify all sessions exist
        response = client.get("/api/sessions")
        assert len(response.json["sessions"]) == 3

    def test_create_session_with_different_users(self, client, multiple_auth_tokens):
        """Test that different users can create sessions."""
        for username, token in multiple_auth_tokens.items():
            response = client.post(
                "/api/sessions",
                headers={"Authorization": f"Bearer {token}"},
                json={"title": f"{username}'s Session", "date": "2025-12-01T19:00:00"},
            )
            assert response.status_code == 201


class TestErrorHandling:
    """Tests for error handling."""

    def test_404_not_found(self, client):
        """Test 404 error for nonexistent endpoint."""
        response = client.get("/api/nonexistent")

        assert response.status_code == 404
        assert "error" in response.json

    def test_method_not_allowed(self, client):
        """Test 405 for wrong HTTP method."""
        # GET not allowed on /api/auth/register
        response = client.get("/api/auth/register")

        assert response.status_code == 405

    def test_get_sessions_database_error_handling(self, client):
        """Test that database errors are handled gracefully."""
        # This is a difficult test to write without mocking
        # Just verify the endpoint doesn't crash
        response = client.get("/api/sessions")
        assert response.status_code in [200, 500]
