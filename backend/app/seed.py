from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import User

SEED_USERS = [("alice", "Alice Owner"), ("bob", "Bob Builder"), ("carol", "Carol Reviewer")]


def seed_users(db: Session) -> None:
    existing = set(db.scalars(select(User.username)))
    db.add_all(User(username=u, display_name=n) for u, n in SEED_USERS if u not in existing)
    db.commit()
