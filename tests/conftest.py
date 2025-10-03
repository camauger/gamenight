"""
Pytest configuration and fixtures for GameNight tests.

This module provides reusable fixtures for testing the Flask application,
including app instances, database setup, test clients, and authentication helpers.
"""

from datetime import datetime, timedelta

import pytest
from werkzeug.security import generate_password_hash

from app import create_app
from models import GameSession, User, db


@pytest.fixture
def app():
    """
    Create and configure a Flask application instance for testing.

    Uses in-memory SQLite database and testing configuration.
    Yields the app instance and cleans up after tests.
    """
    # Set environment variable before creating app to use in-memory database
    import os

    os.environ["DATABASE_URL"] = "sqlite:///:memory:"
    os.environ["JWT_SECRET_KEY"] = "test-secret-key-for-testing"

    # Create app with testing configuration
    app = create_app("testing")
    app.config["TESTING"] = True
    app.config["JWT_ACCESS_TOKEN_EXPIRES"] = 3600

    # Database is already created by create_app, just yield
    with app.app_context():
        yield app
        db.session.remove()
        db.drop_all()

    # Clean up environment
    if "DATABASE_URL" in os.environ:
        del os.environ["DATABASE_URL"]
    if "JWT_SECRET_KEY" in os.environ:
        del os.environ["JWT_SECRET_KEY"]


@pytest.fixture
def client(app):
    """
    Create a test client for making HTTP requests.

    Args:
        app: Flask application fixture

    Returns:
        Flask test client
    """
    return app.test_client()


@pytest.fixture
def runner(app):
    """
    Create a CLI runner for testing Flask commands.

    Args:
        app: Flask application fixture

    Returns:
        Flask CLI test runner
    """
    return app.test_cli_runner()


@pytest.fixture
def sample_user(app):
    """
    Create a sample user in the database.

    Args:
        app: Flask application fixture

    Returns:
        User instance
    """
    with app.app_context():
        user = User(
            username="testuser",
            password_hash=generate_password_hash(
                "TestPass123!", method="pbkdf2:sha256"
            ),
        )
        db.session.add(user)
        db.session.commit()

        # Refresh to get the ID
        db.session.refresh(user)
        return user


@pytest.fixture
def sample_users(app):
    """
    Create multiple sample users in the database.

    Args:
        app: Flask application fixture

    Returns:
        List of User instances
    """
    with app.app_context():
        users = [
            User(
                username="admin",
                password_hash=generate_password_hash(
                    "AdminPass123!", method="pbkdf2:sha256"
                ),
            ),
            User(
                username="player1",
                password_hash=generate_password_hash(
                    "Player123!", method="pbkdf2:sha256"
                ),
            ),
            User(
                username="player2",
                password_hash=generate_password_hash(
                    "Player456!", method="pbkdf2:sha256"
                ),
            ),
        ]

        for user in users:
            db.session.add(user)
        db.session.commit()

        for user in users:
            db.session.refresh(user)

        return users


@pytest.fixture
def sample_session(app):
    """
    Create a sample game session in the database.

    Args:
        app: Flask application fixture

    Returns:
        GameSession instance
    """
    with app.app_context():
        session = GameSession(
            title="D&D Campaign Night",
            date=datetime.now() + timedelta(days=7),
            description="Epic adventure awaits!",
        )
        db.session.add(session)
        db.session.commit()
        db.session.refresh(session)
        return session


@pytest.fixture
def sample_sessions(app):
    """
    Create multiple sample game sessions in the database.

    Args:
        app: Flask application fixture

    Returns:
        List of GameSession instances
    """
    with app.app_context():
        sessions = [
            GameSession(
                title="D&D Campaign: Curse of Strahd",
                date=datetime.now() + timedelta(days=7),
                description="Epic vampire hunting adventure",
            ),
            GameSession(
                title="Catan Tournament",
                date=datetime.now() + timedelta(days=14),
                description="Competitive board gaming",
            ),
            GameSession(
                title="Arkham Horror Night",
                date=datetime.now() + timedelta(days=21),
                description="Cooperative horror game",
            ),
            GameSession(
                title="Pandemic Legacy",
                date=datetime.now() + timedelta(days=28),
                description="Campaign continues",
            ),
            GameSession(
                title="Gloomhaven Session",
                date=datetime.now() + timedelta(days=35),
                description="Tactical dungeon crawling",
            ),
        ]

        for session in sessions:
            db.session.add(session)
        db.session.commit()

        for session in sessions:
            db.session.refresh(session)

        return sessions


@pytest.fixture
def auth_token(client, sample_user):
    """
    Get a valid JWT authentication token.

    Args:
        client: Flask test client
        sample_user: Sample user fixture

    Returns:
        JWT access token string
    """
    response = client.post(
        "/api/auth/login", json={"username": "testuser", "password": "TestPass123!"}
    )
    return response.json["access_token"]


@pytest.fixture
def auth_headers(auth_token):
    """
    Get authorization headers with JWT token.

    Args:
        auth_token: JWT token fixture

    Returns:
        Dictionary with Authorization header
    """
    return {"Authorization": f"Bearer {auth_token}"}


@pytest.fixture
def multiple_auth_tokens(client, sample_users):
    """
    Get JWT tokens for multiple users.

    Args:
        client: Flask test client
        sample_users: Multiple users fixture

    Returns:
        Dictionary mapping usernames to tokens
    """
    tokens = {}
    credentials = {
        "admin": "AdminPass123!",
        "player1": "Player123!",
        "player2": "Player456!",
    }

    for username, password in credentials.items():
        response = client.post(
            "/api/auth/login", json={"username": username, "password": password}
        )
        tokens[username] = response.json["access_token"]

    return tokens
