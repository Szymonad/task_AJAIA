from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import COOKIE_NAME, current_user, make_session_token
from app.config import COOKIE_SECURE, SESSION_MAX_AGE
from app.db import get_db
from app.models import User
from app.schemas import UserOut

router = APIRouter(prefix="/api", tags=["auth"])


class LoginIn(BaseModel):
    username: str


@router.get("/users", response_model=list[UserOut])
def list_users(db: Session = Depends(get_db)):
    """Public on purpose: the login screen lists the seeded demo accounts."""
    return db.scalars(select(User).order_by(User.id)).all()


@router.post("/login", response_model=UserOut)
def login(body: LoginIn, response: Response, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.username == body.username))
    if user is None:
        raise HTTPException(400, "Unknown user")
    response.set_cookie(
        COOKIE_NAME, make_session_token(user.id), max_age=SESSION_MAX_AGE,
        httponly=True, samesite="lax", secure=COOKIE_SECURE,
    )
    return user


@router.post("/logout", status_code=204)
def logout(response: Response):
    response.delete_cookie(COOKIE_NAME)


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(current_user)):
    return user
