"""
GameNight Flask Application Factory.

This module creates and configures the Flask application with all necessary
extensions, blueprints, and error handlers.
"""

import os

from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager

from models import db

jwt = JWTManager()


def create_app(config_name=None):
    """
    Application factory for creating Flask app instances.

    Args:
        config_name: Configuration name ('development', 'testing', 'production')

    Returns:
        Configured Flask application instance
    """
    app = Flask(__name__)

    # Load configuration from environment or use defaults
    configure_app(app, config_name)

    # Initialize extensions
    db.init_app(app)
    jwt.init_app(app)

    # Configure CORS
    configure_cors(app)

    # Register blueprints
    register_blueprints(app)

    # Register error handlers
    register_error_handlers(app)

    # Create database tables
    with app.app_context():
        db.create_all()

    return app


def configure_app(app, config_name=None):
    """Configure the Flask application."""
    if config_name is None:
        config_name = os.getenv("FLASK_ENV", "development")

    # Database configuration
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
        "DATABASE_URL", "sqlite:///instance/tabletop.db"
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
        "pool_pre_ping": True,
        "pool_recycle": 300,
    }

    # JWT configuration
    jwt_secret = os.getenv("JWT_SECRET_KEY")
    if not jwt_secret:
        if config_name == "production":
            raise ValueError(
                "JWT_SECRET_KEY environment variable must be set in production!"
            )
        # Use a development key with warning
        jwt_secret = "dev-secret-key-change-in-production"
        app.logger.warning("Using default JWT_SECRET_KEY - DO NOT USE IN PRODUCTION!")

    app.config["JWT_SECRET_KEY"] = jwt_secret
    app.config["JWT_ACCESS_TOKEN_EXPIRES"] = int(
        os.getenv("JWT_ACCESS_TOKEN_EXPIRES", 3600)
    )

    # Other configuration
    app.config["JSON_SORT_KEYS"] = False


def configure_cors(app):
    """Configure Cross-Origin Resource Sharing (CORS)."""
    allowed_origins = os.getenv("CORS_ORIGINS", "http://localhost:3000")

    # Split multiple origins if comma-separated
    origins = [origin.strip() for origin in allowed_origins.split(",")]

    CORS(
        app,
        resources={
            r"/api/*": {
                "origins": origins,
                "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
                "allow_headers": ["Content-Type", "Authorization"],
                "supports_credentials": True,
            }
        },
    )


def register_blueprints(app):
    """Register Flask blueprints."""
    from auth import auth_bp
    from routes import api_bp

    app.register_blueprint(api_bp, url_prefix="/api")
    app.register_blueprint(auth_bp, url_prefix="/api/auth")


def register_error_handlers(app):
    """Register error handlers for the application."""

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({"error": "Resource not found"}), 404

    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return jsonify({"error": "Internal server error"}), 500

    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({"error": "Bad request"}), 400

    # JWT error handlers
    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return jsonify({"error": "Token has expired"}), 401

    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        return jsonify({"error": "Invalid token"}), 401

    @jwt.unauthorized_loader
    def missing_token_callback(error):
        return jsonify({"error": "Missing authorization token"}), 401


if __name__ == "__main__":
    app = create_app()

    # Check if we should run in debug mode
    debug_mode = os.getenv("FLASK_DEBUG", "False").lower() in ("true", "1", "yes")

    app.run(
        debug=debug_mode,
        host=os.getenv("FLASK_HOST", "127.0.0.1"),
        port=int(os.getenv("FLASK_PORT", 5000)),
    )
