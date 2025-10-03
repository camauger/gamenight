"""
Database models for GameNight application.
"""

from datetime import datetime

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class User(db.Model):
    """User model for authentication."""

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<User {self.username}>"


class GameSession(db.Model):
    """Game session model for tabletop gaming events."""

    __tablename__ = "game_sessions"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    date = db.Column(db.DateTime, nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<GameSession {self.title}>"

    def to_dict(self):
        """Convert session to dictionary for JSON serialization."""
        return {
            "id": self.id,
            "title": self.title,
            "date": self.date.strftime("%Y-%m-%d %H:%M:%S") if self.date else None,
            "description": self.description,
        }
