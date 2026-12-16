from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    username: str
    display_name: str


class DocumentCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)


class DocumentUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    content_html: str | None = Field(default=None, max_length=1_000_000)


class DocumentSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    updated_at: datetime
    owner: UserOut
    is_owner: bool = False


class DocumentOut(DocumentSummary):
    content_html: str
