"""
API routes using Flask Blueprint.
"""

from datetime import datetime

from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from models import GameSession, db

api_bp = Blueprint("api", __name__)


@api_bp.route("/")
def hello_world():
    """Welcome endpoint."""
    return jsonify({"message": "Hello, Tabletop Gamers!", "version": "1.0"}), 200


@api_bp.route("/sessions", methods=["POST"])
@jwt_required()
def create_session():
    """
    Create a new game session.

    Requires JWT authentication.
    Expects JSON with 'title', 'date', and optional 'description'.
    Returns 201 on success, 400/500 on error.
    """
    current_user = get_jwt_identity()
    data = request.get_json()

    if not data:
        return jsonify({"error": "No data provided"}), 400

    # Validate required fields
    if "title" not in data or not data["title"]:
        return jsonify({"error": "Title is required"}), 400

    if "date" not in data:
        return jsonify({"error": "Date is required"}), 400

    # Validate title length
    title = data["title"].strip()
    if len(title) > 100:
        return jsonify({"error": "Title too long (max 100 characters)"}), 400

    if len(title) < 1:
        return jsonify({"error": "Title cannot be empty"}), 400

    # Validate and parse date
    try:
        session_date = datetime.fromisoformat(data["date"])
    except (ValueError, TypeError):
        return (
            jsonify(
                {
                    "error": "Invalid date format. Use ISO 8601 format (YYYY-MM-DDTHH:MM:SS)"
                }
            ),
            400,
        )

    # Validate description (optional)
    description = data.get("description", "").strip()
    if len(description) > 1000:
        return jsonify({"error": "Description too long (max 1000 characters)"}), 400

    try:
        # Create new session
        new_session = GameSession(
            title=title, date=session_date, description=description
        )

        db.session.add(new_session)
        db.session.commit()

        return (
            jsonify(
                {
                    "message": "Session created successfully",
                    "session": new_session.to_dict(),
                }
            ),
            201,
        )

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Failed to create session"}), 500


@api_bp.route("/sessions", methods=["GET"])
def get_sessions():
    """
    Get all game sessions.

    Supports pagination via query parameters:
    - page: Page number (default: 1)
    - per_page: Items per page (default: 20, max: 100)

    Returns list of sessions with pagination metadata.
    """
    try:
        # Get pagination parameters
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 20, type=int)

        # Validate pagination parameters
        if page < 1:
            page = 1
        if per_page < 1 or per_page > 100:
            per_page = 20

        # Query with pagination
        pagination = GameSession.query.order_by(GameSession.date.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )

        # Convert sessions to dictionaries
        sessions = [session.to_dict() for session in pagination.items]

        return (
            jsonify(
                {
                    "sessions": sessions,
                    "pagination": {
                        "page": page,
                        "per_page": per_page,
                        "total": pagination.total,
                        "pages": pagination.pages,
                        "has_next": pagination.has_next,
                        "has_prev": pagination.has_prev,
                    },
                }
            ),
            200,
        )

    except Exception as e:
        return jsonify({"error": "Failed to fetch sessions"}), 500
