"""Initial schema: temples, users, reviews, triggers

Revision ID: 0001
Revises:
Create Date: 2026-03-20
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
import geoalchemy2


revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Enable PostGIS and pg_trgm extensions
    op.execute("CREATE EXTENSION IF NOT EXISTS postgis")
    op.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm")

    # ── users ─────────────────────────────────────────────────────────────────
    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text("gen_random_uuid()")),
        sa.Column("email", sa.Text, nullable=False, unique=True),
        sa.Column("display_name", sa.Text, nullable=False),
        sa.Column("password_hash", sa.Text, nullable=False),
        sa.Column("avatar_url", sa.Text),
        sa.Column("temples_visited", sa.Integer, server_default="0"),
        sa.Column("reviews_written", sa.Integer, server_default="0"),
        sa.Column("joined_at", sa.TIMESTAMP(timezone=True),
                  server_default=sa.text("now()")),
    )

    # ── temples ────────────────────────────────────────────────────────────────
    op.create_table(
        "temples",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text("gen_random_uuid()")),
        sa.Column("name", sa.Text, nullable=False),
        sa.Column("deity", sa.Text),
        sa.Column("location", sa.Text),
        sa.Column("city", sa.Text),
        sa.Column("state", sa.Text, nullable=False),
        sa.Column("district", sa.Text),
        sa.Column("description", sa.Text),
        sa.Column("image_url", sa.Text),
        sa.Column("history", sa.Text),
        sa.Column("significance", sa.Text),
        sa.Column("architectural_style", sa.Text),
        sa.Column("year_built", sa.Text),
        sa.Column("tradition", sa.Text),
        sa.Column("governing_body", sa.Text),
        sa.Column("website", sa.Text),
        sa.Column("festivals", postgresql.ARRAY(sa.Text)),
        sa.Column("image_urls", postgresql.ARRAY(sa.Text)),
        sa.Column("rating_avg", sa.Numeric(3, 2), server_default="0.00"),
        sa.Column("review_count", sa.Integer, server_default="0"),
        sa.Column("tags", postgresql.ARRAY(sa.Text)),
        sa.Column(
            "coordinates",
            geoalchemy2.Geography(geometry_type="POINT", srid=4326),
            nullable=True,
        ),
        sa.Column("wikipedia_title", sa.Text),
        sa.Column("wikipedia_url", sa.Text),
        sa.Column("wikidata_id", sa.Text),
        sa.Column("osm_id", sa.Text),
        sa.Column("source_ids", postgresql.JSONB),
        sa.Column("name_normalized", sa.Text, nullable=False),
        sa.Column("lat_rounded", sa.Numeric(8, 4)),
        sa.Column("lon_rounded", sa.Numeric(8, 4)),
        sa.Column("created_at", sa.TIMESTAMP(timezone=True),
                  server_default=sa.text("now()")),
        sa.Column("updated_at", sa.TIMESTAMP(timezone=True),
                  server_default=sa.text("now()")),
    )

    # Unique indexes for deduplication
    op.create_index(
        "ix_temples_dedup_with_coords",
        "temples",
        ["name_normalized", "lat_rounded", "lon_rounded"],
        unique=True,
        postgresql_where=sa.text("lat_rounded IS NOT NULL"),
    )
    op.create_index(
        "ix_temples_dedup_no_coords",
        "temples",
        ["name_normalized"],
        unique=True,
        postgresql_where=sa.text("lat_rounded IS NULL"),
    )
    # Trigram index for fuzzy name search
    op.execute(
        "CREATE INDEX ix_temples_name_trgm ON temples USING GIN (name gin_trgm_ops)"
    )
    # Spatial index
    op.execute(
        "CREATE INDEX ix_temples_coordinates ON temples USING GIST (coordinates)"
    )

    # ── reviews ────────────────────────────────────────────────────────────────
    op.create_table(
        "reviews",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text("gen_random_uuid()")),
        sa.Column("temple_id", postgresql.UUID(as_uuid=True),
                  sa.ForeignKey("temples.id", ondelete="CASCADE"), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True),
                  sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("rating", sa.SmallInteger, nullable=False),
        sa.Column("title", sa.Text, nullable=False),
        sa.Column("body", sa.Text, nullable=False),
        sa.Column("visit_date", sa.Date),
        sa.Column("crowd_level", sa.Text),
        sa.Column("cleanliness", sa.SmallInteger),
        sa.Column("accessibility", sa.SmallInteger),
        sa.Column("photos", postgresql.ARRAY(sa.Text)),
        sa.Column("helpful_count", sa.Integer, server_default="0"),
        sa.Column("created_at", sa.TIMESTAMP(timezone=True),
                  server_default=sa.text("now()")),
        sa.CheckConstraint("rating BETWEEN 1 AND 5", name="ck_review_rating"),
        sa.CheckConstraint(
            "crowd_level IN ('low', 'moderate', 'high', 'very_high')",
            name="ck_review_crowd_level",
        ),
        sa.CheckConstraint("cleanliness BETWEEN 1 AND 5", name="ck_review_cleanliness"),
        sa.CheckConstraint("accessibility BETWEEN 1 AND 5", name="ck_review_accessibility"),
        sa.UniqueConstraint("temple_id", "user_id", name="uq_review_temple_user"),
    )

    # ── review_helpful_votes ───────────────────────────────────────────────────
    op.create_table(
        "review_helpful_votes",
        sa.Column("review_id", postgresql.UUID(as_uuid=True),
                  sa.ForeignKey("reviews.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("user_id", postgresql.UUID(as_uuid=True),
                  sa.ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
    )

    # ── triggers ───────────────────────────────────────────────────────────────
    op.execute("""
        CREATE OR REPLACE FUNCTION trg_update_temple_rating_fn()
        RETURNS TRIGGER LANGUAGE plpgsql AS $$
        DECLARE
            v_temple_id UUID;
        BEGIN
            v_temple_id := COALESCE(NEW.temple_id, OLD.temple_id);
            UPDATE temples SET
                rating_avg = COALESCE((
                    SELECT AVG(rating) FROM reviews WHERE temple_id = v_temple_id
                ), 0),
                review_count = (
                    SELECT COUNT(*) FROM reviews WHERE temple_id = v_temple_id
                ),
                updated_at = now()
            WHERE id = v_temple_id;
            RETURN NULL;
        END;
        $$;
    """)
    op.execute("""
        CREATE TRIGGER trg_update_temple_rating
        AFTER INSERT OR UPDATE OR DELETE ON reviews
        FOR EACH ROW EXECUTE FUNCTION trg_update_temple_rating_fn();
    """)

    op.execute("""
        CREATE OR REPLACE FUNCTION trg_update_user_stats_fn()
        RETURNS TRIGGER LANGUAGE plpgsql AS $$
        DECLARE
            v_user_id UUID;
        BEGIN
            v_user_id := COALESCE(NEW.user_id, OLD.user_id);
            UPDATE users SET
                reviews_written = (
                    SELECT COUNT(*) FROM reviews WHERE user_id = v_user_id
                ),
                temples_visited = (
                    SELECT COUNT(DISTINCT temple_id) FROM reviews WHERE user_id = v_user_id
                )
            WHERE id = v_user_id;
            RETURN NULL;
        END;
        $$;
    """)
    op.execute("""
        CREATE TRIGGER trg_update_user_stats
        AFTER INSERT OR DELETE ON reviews
        FOR EACH ROW EXECUTE FUNCTION trg_update_user_stats_fn();
    """)


def downgrade() -> None:
    op.execute("DROP TRIGGER IF EXISTS trg_update_user_stats ON reviews")
    op.execute("DROP FUNCTION IF EXISTS trg_update_user_stats_fn")
    op.execute("DROP TRIGGER IF EXISTS trg_update_temple_rating ON reviews")
    op.execute("DROP FUNCTION IF EXISTS trg_update_temple_rating_fn")
    op.drop_table("review_helpful_votes")
    op.drop_table("reviews")
    op.drop_table("temples")
    op.drop_table("users")
