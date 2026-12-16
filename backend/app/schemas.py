from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

Title = Field(min_length=1, max_length=200)


class DocumentCreate(BaseModel):
    title: str = Title


class DocumentUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    content_html: str | None = Field(default=None, max_length=1_000_000)


class DocumentSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    updated_at: datetime


class DocumentOut(DocumentSummary):
    content_html: str
