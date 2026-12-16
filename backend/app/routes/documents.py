from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.access import Need, get_document_for
from app.auth import current_user
from app.db import get_db
from app.models import Document, Share, User
from app.sanitize import clean_html
from app.schemas import DocumentCreate, DocumentOut, DocumentSummary, DocumentUpdate

router = APIRouter(prefix="/api/documents", tags=["documents"])


def _out(doc: Document, user: User, model=DocumentOut):
    return model.model_validate(doc).model_copy(update={"is_owner": doc.owner_id == user.id})


@router.get("", response_model=list[DocumentSummary])
def list_documents(user: User = Depends(current_user), db: Session = Depends(get_db)):
    shared_ids = select(Share.document_id).where(Share.user_id == user.id)
    docs = db.scalars(
        select(Document)
        .where((Document.owner_id == user.id) | Document.id.in_(shared_ids))
        .order_by(Document.updated_at.desc())
    ).all()
    return [_out(d, user, DocumentSummary) for d in docs]


@router.post("", response_model=DocumentOut, status_code=201)
def create_document(body: DocumentCreate, user: User = Depends(current_user), db: Session = Depends(get_db)):
    doc = Document(title=body.title, content_html="", owner_id=user.id)
    db.add(doc)
    db.commit()
    return _out(doc, user)


@router.get("/{doc_id}", response_model=DocumentOut)
def get_document(doc_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    return _out(get_document_for(db, user, doc_id, Need.EDIT), user)


@router.patch("/{doc_id}", response_model=DocumentOut)
def update_document(doc_id: int, body: DocumentUpdate, user: User = Depends(current_user), db: Session = Depends(get_db)):
    doc = get_document_for(db, user, doc_id, Need.EDIT)
    if body.title is not None:
        doc.title = body.title
    if body.content_html is not None:
        if body.base_version is not None and body.base_version != doc.version:
            raise HTTPException(409, "This document was changed by someone else")
        doc.content_html = clean_html(body.content_html)
        doc.version += 1
    db.commit()
    return _out(doc, user)


@router.delete("/{doc_id}", status_code=204)
def delete_document(doc_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    db.delete(get_document_for(db, user, doc_id, Need.OWNER))
    db.commit()
