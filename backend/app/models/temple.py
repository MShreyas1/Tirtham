import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    Text, ARRAY, Numeric, Integer, TIMESTAMP, Index,
    func,
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from geoalchemy2 import Geography

from app.database import Base


class Temple(Base):
    __tablename__ = "temples"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(Text, nullable=False)
    deity: Mapped[str | None] = mapped_column(Text)
    location: Mapped[str | None] = mapped_column(Text)
    city: Mapped[str | None] = mapped_column(Text)
    state: Mapped[str] = mapped_column(Text, nullable=False)
    district: Mapped[str | None] = mapped_column(Text)
    description: Mapped[str | None] = mapped_column(Text)
    image_url: Mapped[str | None] = mapped_column(Text)
    history: Mapped[str | None] = mapped_column(Text)
    significance: Mapped[str | None] = mapped_column(Text)
    architectural_style: Mapped[str | None] = mapped_column(Text)
    year_built: Mapped[str | None] = mapped_column(Text)
    tradition: Mapped[str | None] = mapped_column(Text)
    governing_body: Mapped[str | None] = mapped_column(Text)
    website: Mapped[str | None] = mapped_column(Text)
    festivals: Mapped[list[str] | None] = mapped_column(ARRAY(Text))
    image_urls: Mapped[list[str] | None] = mapped_column(ARRAY(Text))
    rating_avg: Mapped[float] = mapped_column(Numeric(3, 2), default=0.00)
    review_count: Mapped[int] = mapped_column(Integer, default=0)
    tags: Mapped[list[str] | None] = mapped_column(ARRAY(Text))
    coordinates = mapped_column(Geography(geometry_type="POINT", srid=4326), nullable=True)
    wikipedia_title: Mapped[str | None] = mapped_column(Text)
    wikipedia_url: Mapped[str | None] = mapped_column(Text)
    wikidata_id: Mapped[str | None] = mapped_column(Text)
    osm_id: Mapped[str | None] = mapped_column(Text)
    source_ids: Mapped[dict | None] = mapped_column(JSONB)
    name_normalized: Mapped[str] = mapped_column(Text, nullable=False)
    lat_rounded: Mapped[float | None] = mapped_column(Numeric(8, 4))
    lon_rounded: Mapped[float | None] = mapped_column(Numeric(8, 4))
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    reviews: Mapped[list["Review"]] = relationship(  # noqa: F821
        "Review", back_populates="temple", cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index(
            "ix_temples_name_normalized_lat_lon",
            "name_normalized", "lat_rounded", "lon_rounded",
            unique=True,
            postgresql_where=func.text("lat_rounded IS NOT NULL"),
        ),
        Index(
            "ix_temples_name_normalized_no_coords",
            "name_normalized",
            unique=True,
            postgresql_where=func.text("lat_rounded IS NULL"),
        ),
    )
