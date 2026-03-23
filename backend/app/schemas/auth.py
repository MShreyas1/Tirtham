import uuid
from typing import Any

from pydantic import BaseModel, ConfigDict, EmailStr, field_validator
from pydantic.alias_generators import to_camel


class _CamelModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,
    )


class RegisterIn(_CamelModel):
    email: str
    display_name: str
    password: str


class LoginIn(_CamelModel):
    email: str
    password: str


class UserOut(_CamelModel):
    """Matches the frontend User interface exactly."""
    id: str
    display_name: str
    email: str
    avatar: str | None = None
    temples_visited: int = 0
    reviews_written: int = 0
    joined_at: str

    @field_validator("id", mode="before")
    @classmethod
    def coerce_uuid(cls, v: Any) -> str:
        return str(v)

    @field_validator("joined_at", mode="before")
    @classmethod
    def coerce_date(cls, v: Any) -> str:
        return str(v)[:10] if v else ""

    @field_validator("avatar", mode="before")
    @classmethod
    def coerce_avatar(cls, v: Any) -> str | None:
        # Map avatar_url column → avatar field
        return v


class AuthResponse(_CamelModel):
    access_token: str
    user: UserOut
