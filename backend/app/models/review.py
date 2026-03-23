import uuid
from datetime import datetime, date, timezone

from sqlalchemy import Text, Integer, SmallInteger, TIMESTAMP, Date, ARRAY, CheckConstraint, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Review(Base):
    __tablename__ = "reviews"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    temple_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("temples.id", ondelete="CASCADE"), nullable=False
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    rating: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    visit_date: Mapped[date | None] = mapped_column(Date)
    crowd_level: Mapped[str | None] = mapped_column(Text)
    cleanliness: Mapped[int | None] = mapped_column(SmallInteger)
    accessibility: Mapped[int | None] = mapped_column(SmallInteger)
    photos: Mapped[list[str] | None] = mapped_column(ARRAY(Text))
    helpful_count: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    temple: Mapped["Temple"] = relationship("Temple", back_populates="reviews")  # noqa: F821
    user: Mapped["User"] = relationship("User", back_populates="reviews")  # noqa: F821
    helpful_votes: Mapped[list["ReviewHelpfulVote"]] = relationship(
        "ReviewHelpfulVote", back_populates="review", cascade="all, delete-orphan"
    )

    __table_args__ = (
        CheckConstraint("rating BETWEEN 1 AND 5", name="ck_review_rating"),
        CheckConstraint(
            "crowd_level IN ('low', 'moderate', 'high', 'very_high')",
            name="ck_review_crowd_level",
        ),
        CheckConstraint("cleanliness BETWEEN 1 AND 5", name="ck_review_cleanliness"),
        CheckConstraint("accessibility BETWEEN 1 AND 5", name="ck_review_accessibility"),
        # One review per user per temple
        # (defined as unique constraint in migration via UniqueConstraint)
    )


class ReviewHelpfulVote(Base):
    __tablename__ = "review_helpful_votes"

    review_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("reviews.id", ondelete="CASCADE"), primary_key=True
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )

    review: Mapped["Review"] = relationship("Review", back_populates="helpful_votes")
