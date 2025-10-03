"""
Tests for authentication endpoints.

Tests user registration, login, JWT token generation, and validation.
"""

import pytest

from models import User


class TestRegisterEndpoint:
    """Tests for POST /api/auth/register endpoint."""

    def test_register_success(self, client):
        """Test successful user registration."""
        response = client.post(
            "/api/auth/register",
            json={"username": "newuser", "password": "SecurePass123"},
        )

        assert response.status_code == 201
        assert response.json["message"] == "User created successfully"

    def test_register_creates_user_in_database(self, client, app):
        """Test that registration actually creates user in database."""
        client.post(
            "/api/auth/register", json={"username": "dbtest", "password": "DbTest123"}
        )

        with app.app_context():
            user = User.query.filter_by(username="dbtest").first()
            assert user is not None
            assert user.username == "dbtest"

    def test_register_missing_username(self, client):
        """Test registration fails without username."""
        response = client.post("/api/auth/register", json={"password": "SecurePass123"})

        assert response.status_code == 400
        assert "error" in response.json
        assert "required" in response.json["error"].lower()

    def test_register_missing_password(self, client):
        """Test registration fails without password."""
        response = client.post("/api/auth/register", json={"username": "nopassword"})

        assert response.status_code == 400
        assert "error" in response.json
        assert "required" in response.json["error"].lower()

    def test_register_no_data(self, client):
        """Test registration fails with no JSON data."""
        response = client.post("/api/auth/register")

        # Flask returns 415 when no Content-Type header is provided
        assert response.status_code in [400, 415]

    def test_register_empty_username(self, client):
        """Test registration fails with empty username."""
        response = client.post(
            "/api/auth/register", json={"username": "", "password": "SecurePass123"}
        )

        assert response.status_code == 400
        assert "error" in response.json

    def test_register_short_username(self, client):
        """Test registration fails with username < 3 characters."""
        response = client.post(
            "/api/auth/register", json={"username": "ab", "password": "SecurePass123"}
        )

        assert response.status_code == 400
        assert "at least 3 characters" in response.json["error"]

    def test_register_long_username(self, client):
        """Test registration fails with username > 80 characters."""
        long_username = "a" * 81
        response = client.post(
            "/api/auth/register",
            json={"username": long_username, "password": "SecurePass123"},
        )

        assert response.status_code == 400
        assert "too long" in response.json["error"].lower()

    def test_register_invalid_username_characters(self, client):
        """Test registration fails with invalid username characters."""
        invalid_usernames = [
            "user@name",  # @ not allowed
            "user name",  # Space not allowed
            "user.name",  # Period not allowed
            "user#name",  # Hash not allowed
        ]

        for username in invalid_usernames:
            response = client.post(
                "/api/auth/register",
                json={"username": username, "password": "SecurePass123"},
            )
            assert response.status_code == 400
            assert "letters, numbers, underscore, and hyphen" in response.json["error"]

    def test_register_valid_username_characters(self, client):
        """Test registration succeeds with valid username characters."""
        valid_usernames = ["user123", "user_name", "user-name", "User_Name-123"]

        for i, username in enumerate(valid_usernames):
            response = client.post(
                "/api/auth/register",
                json={"username": username, "password": f"SecurePass{i}23"},
            )
            assert response.status_code == 201

    def test_register_short_password(self, client):
        """Test registration fails with password < 8 characters."""
        response = client.post(
            "/api/auth/register", json={"username": "testuser", "password": "Short1"}
        )

        assert response.status_code == 400
        assert "at least 8 characters" in response.json["error"]

    def test_register_long_password(self, client):
        """Test registration fails with password > 128 characters."""
        long_password = "A1" + "a" * 127  # 129 characters
        response = client.post(
            "/api/auth/register",
            json={"username": "longpassuser", "password": long_password},
        )

        assert response.status_code == 400
        assert "too long" in response.json["error"].lower()

    def test_register_password_no_uppercase(self, client):
        """Test registration fails without uppercase letter."""
        response = client.post(
            "/api/auth/register",
            json={"username": "nouppercase", "password": "lowercase123"},
        )

        assert response.status_code == 400
        assert "uppercase" in response.json["error"].lower()

    def test_register_password_no_lowercase(self, client):
        """Test registration fails without lowercase letter."""
        response = client.post(
            "/api/auth/register",
            json={"username": "nolowercase", "password": "UPPERCASE123"},
        )

        assert response.status_code == 400
        assert "lowercase" in response.json["error"].lower()

    def test_register_password_no_digit(self, client):
        """Test registration fails without digit."""
        response = client.post(
            "/api/auth/register",
            json={"username": "nodigit", "password": "NoDigitsHere"},
        )

        assert response.status_code == 400
        assert "digit" in response.json["error"].lower()

    def test_register_duplicate_username(self, client, sample_user):
        """Test registration fails with duplicate username."""
        response = client.post(
            "/api/auth/register",
            json={"username": "testuser", "password": "AnotherPass123"},
        )

        assert response.status_code == 409
        assert "already taken" in response.json["error"].lower()

    def test_register_username_case_sensitive(self, client, sample_user):
        """Test that usernames are case-sensitive."""
        # testuser already exists, try TestUser
        response = client.post(
            "/api/auth/register",
            json={"username": "TestUser", "password": "SecurePass123"},
        )

        # Should succeed because usernames are case-sensitive
        assert response.status_code == 201

    def test_register_whitespace_trimming(self, client):
        """Test that username whitespace is trimmed."""
        response = client.post(
            "/api/auth/register",
            json={"username": "  spaceuser  ", "password": "SecurePass123"},
        )

        assert response.status_code == 201

        # Verify user was created with trimmed username
        response = client.post(
            "/api/auth/login",
            json={"username": "spaceuser", "password": "SecurePass123"},
        )
        assert response.status_code == 200


class TestLoginEndpoint:
    """Tests for POST /api/auth/login endpoint."""

    def test_login_success(self, client, sample_user):
        """Test successful login."""
        response = client.post(
            "/api/auth/login", json={"username": "testuser", "password": "TestPass123!"}
        )

        assert response.status_code == 200
        assert "access_token" in response.json
        assert isinstance(response.json["access_token"], str)
        assert len(response.json["access_token"]) > 20  # JWT tokens are long

    def test_login_wrong_password(self, client, sample_user):
        """Test login fails with wrong password."""
        response = client.post(
            "/api/auth/login",
            json={"username": "testuser", "password": "WrongPassword123"},
        )

        assert response.status_code == 401
        assert "error" in response.json
        assert "invalid" in response.json["error"].lower()

    def test_login_nonexistent_user(self, client):
        """Test login fails with nonexistent username."""
        response = client.post(
            "/api/auth/login",
            json={"username": "nonexistent", "password": "SomePass123"},
        )

        assert response.status_code == 401
        assert "invalid" in response.json["error"].lower()

    def test_login_missing_username(self, client):
        """Test login fails without username."""
        response = client.post("/api/auth/login", json={"password": "TestPass123!"})

        assert response.status_code == 400
        assert "required" in response.json["error"].lower()

    def test_login_missing_password(self, client):
        """Test login fails without password."""
        response = client.post("/api/auth/login", json={"username": "testuser"})

        assert response.status_code == 400
        assert "required" in response.json["error"].lower()

    def test_login_no_data(self, client):
        """Test login fails with no JSON data."""
        response = client.post("/api/auth/login")

        # Flask returns 415 when no Content-Type header is provided
        assert response.status_code in [400, 415]

    def test_login_empty_credentials(self, client):
        """Test login fails with empty credentials."""
        response = client.post("/api/auth/login", json={"username": "", "password": ""})

        assert response.status_code == 400
        assert "required" in response.json["error"].lower()

    def test_login_whitespace_username(self, client, sample_user):
        """Test login trims whitespace from username."""
        response = client.post(
            "/api/auth/login",
            json={"username": "  testuser  ", "password": "TestPass123!"},
        )

        assert response.status_code == 200
        assert "access_token" in response.json

    def test_login_case_sensitive_username(self, client, sample_user):
        """Test that username login is case-sensitive."""
        response = client.post(
            "/api/auth/login",
            json={"username": "TestUser", "password": "TestPass123!"},  # Wrong case
        )

        assert response.status_code == 401

    def test_login_multiple_users(self, client, sample_users):
        """Test logging in with multiple different users."""
        credentials = [
            ("admin", "AdminPass123!"),
            ("player1", "Player123!"),
            ("player2", "Player456!"),
        ]

        for username, password in credentials:
            response = client.post(
                "/api/auth/login", json={"username": username, "password": password}
            )
            assert response.status_code == 200
            assert "access_token" in response.json

    def test_login_token_is_valid_jwt(self, client, sample_user):
        """Test that login returns a valid JWT token format."""
        response = client.post(
            "/api/auth/login", json={"username": "testuser", "password": "TestPass123!"}
        )

        token = response.json["access_token"]

        # JWT tokens have 3 parts separated by dots
        parts = token.split(".")
        assert len(parts) == 3

        # Each part should be base64-encoded (alphanumeric + - _ =)
        import re

        for part in parts:
            assert re.match(r"^[A-Za-z0-9_-]+$", part)


class TestJWTAuthentication:
    """Tests for JWT token authentication."""

    def test_token_can_access_protected_endpoint(
        self, client, auth_headers, sample_user
    ):
        """Test that valid token can access protected endpoints."""
        response = client.post(
            "/api/sessions",
            headers=auth_headers,
            json={
                "title": "Test Session",
                "date": "2025-12-01T19:00:00",
                "description": "Test",
            },
        )

        assert response.status_code == 201

    def test_invalid_token_rejected(self, client):
        """Test that invalid token is rejected."""
        response = client.post(
            "/api/sessions",
            headers={"Authorization": "Bearer invalid-token-here"},
            json={"title": "Test Session", "date": "2025-12-01T19:00:00"},
        )

        assert response.status_code == 401
        assert "error" in response.json

    def test_missing_token_rejected(self, client):
        """Test that requests without token are rejected."""
        response = client.post(
            "/api/sessions",
            json={"title": "Test Session", "date": "2025-12-01T19:00:00"},
        )

        assert response.status_code == 401
        assert "error" in response.json

    def test_malformed_authorization_header(self, client):
        """Test that malformed Authorization header is rejected."""
        # Missing "Bearer " prefix
        response = client.post(
            "/api/sessions",
            headers={"Authorization": "some-token"},
            json={"title": "Test", "date": "2025-12-01T19:00:00"},
        )

        assert response.status_code in [401, 422]
