import uuid
from typing import Any

from pydantic import BaseModel, ConfigDict, field_validator
from pydantic.alias_generators import to_camel


class _CamelModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,
    )


class Coordinates(_CamelModel):
    latitude: float
    longitude: float


class TempleListItem(_CamelModel):
    """Matches the frontend Temple interface exactly."""
    id: str
    name: str
    deity: str
    location: str
    city: str
    state: str
    description: str
    image_url: str
    rating: float
    review_count: int
    tags: list[str]
    coordinates: Coordinates | None = None

    @field_validator("id", mode="before")
    @classmethod
    def coerce_uuid(cls, v: Any) -> str:
        return str(v)

    @field_validator("deity", "location", "city", "description", "image_url", mode="before")
    @classmethod
    def default_empty(cls, v: Any) -> str:
        return v or ""

    @field_validator("tags", mode="before")
    @classmethod
    def default_tags(cls, v: Any) -> list[str]:
        return v or []

    @field_validator("rating", mode="before")
    @classmethod
    def coerce_rating(cls, v: Any) -> float:
        return float(v) if v is not None else 0.0


class TempleDetail(TempleListItem):
    """Extended temple detail — superset of TempleListItem."""
    history: str | None = None
    significance: str | None = None
    architectural_style: str | None = None
    year_built: str | None = None
    tradition: str | None = None
    governing_body: str | None = None
    website: str | None = None
    festivals: list[str] = []
    image_urls: list[str] = []
    wikipedia_url: str | None = None

    @field_validator("festivals", "image_urls", mode="before")
    @classmethod
    def default_list(cls, v: Any) -> list[str]:
        return v or []


class TempleListResponse(_CamelModel):
    total: int
    temples: list[TempleListItem]
