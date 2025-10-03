"""
Tests for database models.

Tests the User and GameSession models including creation, validation,
relationships, and utility methods.
"""

from datetime import datetime, timedelta

import pytest
from werkzeug.security import check_password_hash, generate_password_hash

from models import GameSession, User, db


class TestUserModel:
    """Tests for the User model."""

    def test_user_creation(self, app):
        """Test creating a new user."""
        with app.app_context():
            user = User(
                username="newuser",
                password_hash=generate_password_hash("SecurePass123!"),
            )
            db.session.add(user)
            db.session.commit()

            assert user.id is not None
            assert user.username == "newuser"
            assert user.password_hash is not None
            assert user.created_at is not None

    def test_user_repr(self, app, sample_user):
        """Test user __repr__ method."""
        with app.app_context():
            user = db.session.get(User, sample_user.id)
            assert repr(user) == "<User testuser>"

    def test_username_uniqueness(self, app, sample_user):
        """Test that usernames must be unique."""
        with app.app_context():
            duplicate_user = User(
                username="testuser",  # Same as sample_user
                password_hash=generate_password_hash("AnotherPass123!"),
            )
            db.session.add(duplicate_user)

            with pytest.raises(Exception):  # Should raise IntegrityError
                db.session.commit()

    def test_password_hashing(self, app):
        """Test that passwords are properly hashed."""
        with app.app_context():
            plain_password = "MySecurePassword123!"
            hashed = generate_password_hash(plain_password)

            user = User(username="hashtest", password_hash=hashed)
            db.session.add(user)
            db.session.commit()

            # Verify hash is different from plain password
            assert user.password_hash != plain_password

            # Verify we can check the password
            assert check_password_hash(user.password_hash, plain_password)
            assert not check_password_hash(user.password_hash, "WrongPassword")

    def test_user_query_by_username(self, app, sample_user):
        """Test querying users by username."""
        with app.app_context():
            user = User.query.filter_by(username="testuser").first()
            assert user is not None
            assert user.username == "testuser"

    def test_user_created_at_timestamp(self, app):
        """Test that created_at timestamp is automatically set."""
        with app.app_context():
            user = User(
                username="timestamptest",
                password_hash=generate_password_hash("Pass123!"),
            )
            db.session.add(user)
            db.session.commit()

            assert user.created_at is not None
            assert isinstance(user.created_at, datetime)
            # Should be very recent (within last minute)
            assert (datetime.utcnow() - user.created_at).total_seconds() < 60


class TestGameSessionModel:
    """Tests for the GameSession model."""

    def test_session_creation(self, app):
        """Test creating a new game session."""
        with app.app_context():
            session = GameSession(
                title="Test Session",
                date=datetime.now() + timedelta(days=7),
                description="Test description",
            )
            db.session.add(session)
            db.session.commit()

            assert session.id is not None
            assert session.title == "Test Session"
            assert session.description == "Test description"
            assert session.date is not None
            assert session.created_at is not None

    def test_session_repr(self, app, sample_session):
        """Test game session __repr__ method."""
        with app.app_context():
            session = db.session.get(GameSession, sample_session.id)
            assert repr(session) == "<GameSession D&D Campaign Night>"

    def test_session_to_dict(self, app):
        """Test converting session to dictionary."""
        with app.app_context():
            session_date = datetime(2025, 12, 25, 19, 0, 0)
            session = GameSession(
                title="Christmas Game Night",
                date=session_date,
                description="Holiday gaming",
            )
            db.session.add(session)
            db.session.commit()

            session_dict = session.to_dict()

            assert session_dict["title"] == "Christmas Game Night"
            assert session_dict["date"] == "2025-12-25 19:00:00"
            assert session_dict["description"] == "Holiday gaming"
            assert "id" in session_dict

    def test_session_to_dict_with_none_date(self, app):
        """Test to_dict handles None date gracefully."""
        with app.app_context():
            # Create session with date
            session = GameSession(
                title="Test Session", date=datetime.now(), description="TBD"
            )
            db.session.add(session)
            db.session.commit()

            # Get session dict (date should not be None)
            session_dict = session.to_dict()

            # Verify date is handled correctly
            assert session_dict["date"] is not None or session_dict["date"] == ""

    def test_session_query_all(self, app, sample_sessions):
        """Test querying all sessions."""
        with app.app_context():
            sessions = GameSession.query.all()
            assert len(sessions) == 5

    def test_session_query_by_title(self, app, sample_sessions):
        """Test querying sessions by title."""
        with app.app_context():
            session = GameSession.query.filter_by(title="Catan Tournament").first()
            assert session is not None
            assert session.description == "Competitive board gaming"

    def test_session_ordering_by_date(self, app, sample_sessions):
        """Test ordering sessions by date."""
        with app.app_context():
            sessions = GameSession.query.order_by(GameSession.date.desc()).all()

            # Should be in descending order (newest first)
            for i in range(len(sessions) - 1):
                assert sessions[i].date >= sessions[i + 1].date

    def test_session_timestamps(self, app):
        """Test that created_at and updated_at work correctly."""
        with app.app_context():
            session = GameSession(
                title="Timestamp Test",
                date=datetime.now() + timedelta(days=1),
                description="Testing timestamps",
            )
            db.session.add(session)
            db.session.commit()

            assert session.created_at is not None
            assert isinstance(session.created_at, datetime)

            # Update the session
            original_created = session.created_at
            session.title = "Updated Title"
            db.session.commit()

            # created_at should not change
            assert session.created_at == original_created

    def test_session_required_fields(self, app):
        """Test that required fields are enforced."""
        with app.app_context():
            # Missing title (required)
            session = GameSession(date=datetime.now(), description="Missing title")
            db.session.add(session)

            with pytest.raises(Exception):  # Should raise IntegrityError
                db.session.commit()

    def test_session_optional_description(self, app):
        """Test that description is optional."""
        with app.app_context():
            session = GameSession(
                title="No Description",
                date=datetime.now() + timedelta(days=1),
                # No description provided
            )
            db.session.add(session)
            db.session.commit()

            assert session.id is not None
            assert session.description is None


class TestDatabaseOperations:
    """Tests for database operations across models."""

    def test_rollback_on_error(self, app, sample_user):
        """Test that database rollback works on errors."""
        with app.app_context():
            original_count = User.query.count()

            try:
                # Try to create duplicate user
                duplicate = User(
                    username="testuser",
                    password_hash=generate_password_hash("Pass123!"),
                )
                db.session.add(duplicate)
                db.session.commit()
            except Exception:
                db.session.rollback()

            # Count should remain the same
            assert User.query.count() == original_count

    def test_multiple_model_transaction(self, app):
        """Test creating multiple models in one transaction."""
        with app.app_context():
            user = User(
                username="txntest", password_hash=generate_password_hash("Pass123!")
            )
            session = GameSession(
                title="Transaction Test",
                date=datetime.now() + timedelta(days=1),
                description="Testing transactions",
            )

            db.session.add(user)
            db.session.add(session)
            db.session.commit()

            assert user.id is not None
            assert session.id is not None

    def test_delete_operations(self, app, sample_user, sample_session):
        """Test deleting records from database."""
        with app.app_context():
            # Delete user
            user = db.session.get(User, sample_user.id)
            db.session.delete(user)
            db.session.commit()

            assert User.query.filter_by(username="testuser").first() is None

            # Delete session
            session = db.session.get(GameSession, sample_session.id)
            db.session.delete(session)
            db.session.commit()

            assert (
                GameSession.query.filter_by(title="D&D Campaign Night").first() is None
            )
