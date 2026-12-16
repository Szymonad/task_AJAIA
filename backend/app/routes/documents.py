from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Document
from app.schemas import DocumentCreate, DocumentOut, DocumentSummary, DocumentUpdate

router = APIRouter(prefix="/api/documents", tags=["documents"])


def _get_or_404(db: Session, doc_id: int) -> Document:
    doc = db.get(Document, doc_id)
    if doc is None:
        raise HTTPException(404, "Document not found")
    return doc


@router.get("", response_model=list[DocumentSummary])
def list_documents(db: Session = Depends(get_db)):
    return db.scalars(select(Document).order_by(Document.updated_at.desc())).all()


@router.post("", response_model=DocumentOut, status_code=201)
def create_document(body: DocumentCreate, db: Session = Depends(get_db)):
    doc = Document(title=body.title, content_html="")
    db.add(doc)
    db.commit()
    return doc


@router.get("/{doc_id}", response_model=DocumentOut)
def get_document(doc_id: int, db: Session = Depends(get_db)):
    return _get_or_404(db, doc_id)


@router.patch("/{doc_id}", response_model=DocumentOut)
def update_document(doc_id: int, body: DocumentUpdate, db: Session = Depends(get_db)):
    doc = _get_or_404(db, doc_id)
    if body.title is not None:
        doc.title = body.title
    if body.content_html is not None:
        doc.content_html = body.content_html
    db.commit()
    return doc


@router.delete("/{doc_id}", status_code=204)
def delete_document(doc_id: int, db: Session = Depends(get_db)):
    db.delete(_get_or_404(db, doc_id))
    db.commit()
