from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.access import Need, get_document_for
from app.auth import current_user
from app.db import get_db
from app.models import Share, User
from app.schemas import UserOut

router = APIRouter(prefix="/api/documents/{doc_id}/shares", tags=["sharing"])


class ShareIn(BaseModel):
    username: str


def _shared_users(db: Session, doc_id: int) -> list[User]:
    return list(db.scalars(select(User).join(Share, Share.user_id == User.id).where(Share.document_id == doc_id).order_by(User.id)))


@router.get("", response_model=list[UserOut])
def list_shares(doc_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    get_document_for(db, user, doc_id, Need.OWNER)
    return _shared_users(db, doc_id)


@router.post("", response_model=list[UserOut])
def grant(doc_id: int, body: ShareIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    doc = get_document_for(db, user, doc_id, Need.OWNER)
    target = db.scalar(select(User).where(User.username == body.username))
    if target is None:
        raise HTTPException(400, "Unknown user")
    if target.id == doc.owner_id:
        raise HTTPException(400, "The owner already has access")
    exists = db.scalar(select(Share.id).where(Share.document_id == doc_id, Share.user_id == target.id))
    if exists is None:
        db.add(Share(document_id=doc_id, user_id=target.id))
        db.commit()
    return _shared_users(db, doc_id)


@router.delete("/{user_id}", response_model=list[UserOut])
def revoke(doc_id: int, user_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    get_document_for(db, user, doc_id, Need.OWNER)
    share = db.scalar(select(Share).where(Share.document_id == doc_id, Share.user_id == user_id))
    if share is not None:
        db.delete(share)
        db.commit()
    return _shared_users(db, doc_id)
