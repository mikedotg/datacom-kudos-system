#!/usr/bin/env python3
"""
Seed script to populate the Kudos database with sample data.
Run this after starting the app for the first time.
"""

from app import app, db, User, Kudos
from datetime import datetime, timedelta


def seed():
    """Populate database with sample users and kudos."""
    with app.app_context():
        db.create_all()

        # Check if data already exists
        if User.query.first():
            print("Database already has data. Skipping seed.")
            return

        # Create sample users
        users = [
            User(name="Maya Chen", email="maya.chen@datacom.com", is_admin=True),
            User(name="Sam Torres", email="sam.torres@datacom.com", is_admin=False),
            User(name="Jordan Lee", email="jordan.lee@datacom.com", is_admin=False),
            User(name="Alex Patel", email="alex.patel@datacom.com", is_admin=False),
            User(name="Riley Kim", email="riley.kim@datacom.com", is_admin=False),
            User(name="Mike Nguyen", email="mike.nguyen@datacom.com", is_admin=False),
        ]
        db.session.add_all(users)
        db.session.commit()
        print(f"Created {len(users)} users")

        # Create sample kudos
        now = datetime.utcnow()
        kudos_entries = [
            Kudos(
                sender_id=2, recipient_id=1,
                message="Thanks for the amazing code review, Maya! Your feedback on the API design was spot on.",
                created_at=now - timedelta(hours=2),
            ),
            Kudos(
                sender_id=3, recipient_id=4,
                message="Alex, your presentation to the client was incredible. You made the whole team look great!",
                created_at=now - timedelta(hours=5),
            ),
            Kudos(
                sender_id=1, recipient_id=5,
                message="Riley, thanks for staying late to help debug that deployment issue. Real team player!",
                created_at=now - timedelta(hours=8),
            ),
            Kudos(
                sender_id=4, recipient_id=6,
                message="Mike, your documentation on the new onboarding process is so clear. New starters will love it!",
                created_at=now - timedelta(days=1),
            ),
            Kudos(
                sender_id=5, recipient_id=2,
                message="Sam, thanks for pairing with me on that tricky SQL migration. Learned so much!",
                created_at=now - timedelta(days=1, hours=3),
            ),
            Kudos(
                sender_id=6, recipient_id=3,
                message="Jordan, your initiative on the accessibility audit was fantastic. The portal is so much better now.",
                created_at=now - timedelta(days=2),
            ),
        ]
        db.session.add_all(kudos_entries)
        db.session.commit()
        print(f"Created {len(kudos_entries)} kudos entries")
        print("Seed complete!")


if __name__ == "__main__":
    seed()
