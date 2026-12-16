from datetime import datetime, timezone

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.config import MAX_CONTENT_CHARS


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    username: str
    display_name: str


class DocumentCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)


class DocumentUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    content_html: str | None = Field(default=None, max_length=MAX_CONTENT_CHARS)
    base_version: int | None = None  # version the client edited; mismatch -> 409

    @model_validator(mode="after")
    def content_needs_base_version(self):
        # Without it a client could bypass conflict detection and overwrite others' edits.
        if self.content_html is not None and self.base_version is None:
            raise ValueError("base_version is required when saving content")
        return self


class DocumentSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    updated_at: datetime
    owner: UserOut
    is_owner: bool = False

    @field_validator("updated_at")
    @classmethod
    def assume_utc(cls, v: datetime) -> datetime:
        # SQLite drops tzinfo; values are always written in UTC.
        return v if v.tzinfo else v.replace(tzinfo=timezone.utc)


class DocumentOut(DocumentSummary):
    content_html: str
    version: int
