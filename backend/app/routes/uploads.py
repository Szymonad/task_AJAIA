from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.auth import current_user
from app.config import MAX_UPLOAD_BYTES
from app.db import get_db
from app.importers import ImportErrorBadFile, file_to_document
from app.models import Document, User
from app.routes.documents import _out
from app.schemas import DocumentOut

router = APIRouter(prefix="/api/documents", tags=["import"])


@router.post("/import", response_model=DocumentOut, status_code=201)
async def import_document(file: UploadFile = File(...), user: User = Depends(current_user), db: Session = Depends(get_db)):
    data = await file.read(MAX_UPLOAD_BYTES + 1)
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(413, f"File is larger than {MAX_UPLOAD_BYTES // (1024 * 1024)} MB")
    try:
        title, content = file_to_document(file.filename or "", data)
    except ImportErrorBadFile as e:
        raise HTTPException(400, str(e))
    doc = Document(title=title, content_html=content, owner_id=user.id)
    db.add(doc)
    db.commit()
    return _out(doc, user)
