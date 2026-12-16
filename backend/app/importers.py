"""Convert an uploaded file into sanitized editor HTML."""
import html
import io
import zipfile
from pathlib import PurePath

import mammoth
import markdown

from app.config import IMPORT_EXTENSIONS, MAX_CONTENT_CHARS, MAX_DOCX_UNCOMPRESSED_BYTES
from app.sanitize import clean_html


class ImportErrorBadFile(ValueError):
    pass


def _decode_text(data: bytes) -> str:
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise ImportErrorBadFile("File is not valid UTF-8 text")


def _txt_to_html(text: str) -> str:
    paragraphs = [p for p in text.replace("\r\n", "\n").split("\n\n") if p.strip()]
    return "".join(f"<p>{html.escape(p).replace(chr(10), '<br>')}</p>" for p in paragraphs)


def _docx_to_html(data: bytes) -> str:
    # A 2 MB .docx can inflate to gigabytes; check before mammoth unpacks it into memory.
    try:
        unpacked = sum(i.file_size for i in zipfile.ZipFile(io.BytesIO(data)).infolist())
    except zipfile.BadZipFile:
        raise ImportErrorBadFile("Could not read this .docx file")
    if unpacked > MAX_DOCX_UNCOMPRESSED_BYTES:
        raise ImportErrorBadFile("This .docx file is too large once unpacked")
    try:
        return mammoth.convert_to_html(io.BytesIO(data)).value
    except Exception:  # mammoth raises zipfile/KeyError/etc. for corrupt files
        raise ImportErrorBadFile("Could not read this .docx file")


def file_to_document(filename: str, data: bytes) -> tuple[str, str]:
    """Return (title, sanitized html). Raises ImportErrorBadFile for unsupported or unreadable input."""
    path = PurePath(filename or "")
    ext = path.suffix.lower()
    if ext not in IMPORT_EXTENSIONS:
        raise ImportErrorBadFile(f"Unsupported file type. Allowed: {', '.join(IMPORT_EXTENSIONS)}")
    if not data:
        raise ImportErrorBadFile("File is empty")

    if ext == ".docx":
        body = _docx_to_html(data)
    elif ext == ".md":
        body = markdown.markdown(_decode_text(data))
    else:
        body = _txt_to_html(_decode_text(data))

    title = (path.stem.strip() or "Imported document")[:200]
    content = clean_html(body)
    if len(content) > MAX_CONTENT_CHARS:
        raise ImportErrorBadFile("This file is too long to edit once converted")
    return title, content
