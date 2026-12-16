"""Mock authentication: pick one of the seeded accounts, no password.

The session is a signed cookie holding the user id, so it cannot be forged
without SECRET_KEY. Real auth (passwords/OAuth) is out of scope.
"""
from fastapi import Depends, HTTPException, Request
from itsdangerous import BadSignature, URLSafeTimedSerializer
from sqlalchemy.orm import Session

from app.config import SECRET_KEY, SESSION_MAX_AGE
from app.db import get_db
from app.models import User

COOKIE_NAME = "session"
_serializer = URLSafeTimedSerializer(SECRET_KEY, salt="session")


def make_session_token(user_id: int) -> str:
    return _serializer.dumps(user_id)


def current_user(request: Request, db: Session = Depends(get_db)) -> User:
    token = request.cookies.get(COOKIE_NAME)
    if not token:
        raise HTTPException(401, "Not signed in")
    try:
        user_id = _serializer.loads(token, max_age=SESSION_MAX_AGE)
    except BadSignature:
        raise HTTPException(401, "Session expired, sign in again")
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(401, "Not signed in")
    return user
