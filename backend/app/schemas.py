from datetime import datetime, timezone

from pydantic import BaseModel, ConfigDict, Field, field_validator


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
    base_version: int | None = None  # version the client edited; mismatch -> 409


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
