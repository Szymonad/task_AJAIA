from enum import Enum

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Document, Share, User


class Need(Enum):
    EDIT = "edit"    # owner or anyone the document is shared with
    OWNER = "owner"  # delete, manage sharing


def get_document_for(db: Session, user: User, doc_id: int, need: Need) -> Document:
    """Load a document the user may act on.

    No access at all -> 404, so ids of other people's documents are not revealed.
    Shared but owner-only action -> 403.
    """
    doc = db.get(Document, doc_id)
    if doc is None:
        raise HTTPException(404, "Document not found")
    if doc.owner_id == user.id:
        return doc
    shared = db.scalar(select(Share.id).where(Share.document_id == doc_id, Share.user_id == user.id))
    if shared is None:
        raise HTTPException(404, "Document not found")
    if need is Need.OWNER:
        raise HTTPException(403, "Only the owner can do this")
    return doc
