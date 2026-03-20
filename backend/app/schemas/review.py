import uuid
from datetime import date
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator
from pydantic.alias_generators import to_camel


class _CamelModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,
    )


class ReviewCreate(_CamelModel):
    rating: int = Field(..., ge=1, le=5)
    title: str
    body: str
    visit_date: date | None = None
    crowd_level: str | None = None
    cleanliness: int | None = Field(None, ge=1, le=5)
    accessibility: int | None = Field(None, ge=1, le=5)
    photos: list[str] = []


class ReviewOut(_CamelModel):
    """Matches the frontend Review interface exactly."""
    id: str
    temple_id: str
    user_id: str
    user_name: str
    user_avatar: str | None = None
    rating: int
    title: str
    body: str
    visit_date: str
    crowd_level: str
    cleanliness: int
    accessibility: int
    photos: list[str] = []
    # Frontend uses "helpful" not "helpful_count"
    helpful: int = Field(0, alias="helpful")
    created_at: str

    model_config = ConfigDict(
        populate_by_name=True,
        from_attributes=True,
    )

    @field_validator("id", "temple_id", "user_id", mode="before")
    @classmethod
    def coerce_uuid(cls, v: Any) -> str:
        return str(v)

    @field_validator("visit_date", "created_at", mode="before")
    @classmethod
    def coerce_date(cls, v: Any) -> str:
        if v is None:
            return ""
        return str(v)[:10]  # YYYY-MM-DD

    @field_validator("crowd_level", mode="before")
    @classmethod
    def default_crowd(cls, v: Any) -> str:
        return v or "moderate"

    @field_validator("cleanliness", "accessibility", mode="before")
    @classmethod
    def default_score(cls, v: Any) -> int:
        return v or 0

    @field_validator("photos", mode="before")
    @classmethod
    def default_photos(cls, v: Any) -> list[str]:
        return v or []


class ReviewFeedItem(ReviewOut):
    temple_name: str = ""

    model_config = ConfigDict(
        populate_by_name=True,
        from_attributes=True,
    )


class ReviewListResponse(_CamelModel):
    total: int
    reviews: list[ReviewOut]


class ReviewFeedResponse(_CamelModel):
    total: int
    reviews: list[ReviewFeedItem]


class HelpfulResponse(_CamelModel):
    helpful_count: int
