"""
Database seeding script for GameNight application.

This script populates the database with sample users and game sessions
for development and testing purposes.
"""

from datetime import datetime, timedelta

from werkzeug.security import generate_password_hash

from app import create_app
from models import GameSession, User, db


def seed_database():
    """Seed the database with sample data."""
    app = create_app()

    with app.app_context():
        print("🌱 Seeding database...")

        # Create users if they don't exist
        users_created = 0

        if not User.query.filter_by(username="admin").first():
            admin = User(
                username="admin",
                password_hash=generate_password_hash(
                    "AdminPass123!", method="pbkdf2:sha256"
                ),
            )
            db.session.add(admin)
            users_created += 1
            print("  ✅ Created admin user (username: admin, password: AdminPass123!)")

        if not User.query.filter_by(username="testuser").first():
            test_user = User(
                username="testuser",
                password_hash=generate_password_hash(
                    "TestPass123!", method="pbkdf2:sha256"
                ),
            )
            db.session.add(test_user)
            users_created += 1
            print("  ✅ Created test user (username: testuser, password: TestPass123!)")

        if not User.query.filter_by(username="player1").first():
            player = User(
                username="player1",
                password_hash=generate_password_hash(
                    "Player123!", method="pbkdf2:sha256"
                ),
            )
            db.session.add(player)
            users_created += 1
            print("  ✅ Created player user (username: player1, password: Player123!)")

        # Create sample game sessions
        sessions_created = 0

        sessions_data = [
            {
                "title": "D&D Campaign: Curse of Strahd",
                "date": datetime.now() + timedelta(days=7, hours=19),
                "description": "Epic vampire hunting adventure in the gothic realm of Barovia. New players welcome!",
            },
            {
                "title": "Catan Tournament",
                "date": datetime.now() + timedelta(days=14, hours=14),
                "description": "Competitive Settlers of Catan tournament. Prizes for top 3 players!",
            },
            {
                "title": "Arkham Horror Night",
                "date": datetime.now() + timedelta(days=21, hours=18),
                "description": "Cooperative horror game night. Save the world from ancient evils!",
            },
            {
                "title": "Pandemic Legacy Campaign",
                "date": datetime.now() + timedelta(days=28, hours=19, minutes=30),
                "description": "Continuing our legacy campaign. Session 4 - The stakes are higher than ever!",
            },
            {
                "title": "Gloomhaven Session",
                "date": datetime.now() + timedelta(days=35, hours=13),
                "description": "Tactical dungeon crawling RPG. Experienced players only, campaign ongoing.",
            },
        ]

        for session_data in sessions_data:
            # Check if session already exists (by title)
            if not GameSession.query.filter_by(title=session_data["title"]).first():
                session = GameSession(**session_data)
                db.session.add(session)
                sessions_created += 1

        # Commit all changes
        try:
            db.session.commit()
            print(f"\n✨ Database seeded successfully!")
            print(f"   - Users created: {users_created}")
            print(f"   - Sessions created: {sessions_created}")

            # Display summary
            total_users = User.query.count()
            total_sessions = GameSession.query.count()
            print(f"\n📊 Database Summary:")
            print(f"   - Total users: {total_users}")
            print(f"   - Total sessions: {total_sessions}")

            print("\n🔑 Test Credentials:")
            print("   - admin / AdminPass123!")
            print("   - testuser / TestPass123!")
            print("   - player1 / Player123!")

        except Exception as e:
            db.session.rollback()
            print(f"\n❌ Error seeding database: {str(e)}")


if __name__ == "__main__":
    seed_database()
