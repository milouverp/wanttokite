"""Initial schema: operators, spots, schools, trips, wind_stats, reviews.

Revision ID: 0001
Revises:
Create Date: 2026-11-30
"""

from collections.abc import Sequence

import geoalchemy2
import pgvector.sqlalchemy
import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

LEVEL = postgresql.ENUM(
    "beginner", "intermediate", "advanced", "expert", "all", name="level", create_type=False
)
WATER_TYPE = postgresql.ENUM(
    "flat", "shallow", "chop", "waves", "reef", "current", name="water_type", create_type=False
)


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS postgis")
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    LEVEL.create(op.get_bind(), checkfirst=True)
    WATER_TYPE.create(op.get_bind(), checkfirst=True)

    op.create_table(
        "operators",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("slug", sa.String(length=120), nullable=False),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("country_of_origin", sa.String(length=2), nullable=True),
        sa.Column("website", sa.String(length=500), nullable=True),
        sa.Column("kind", sa.String(length=200), nullable=True),
        sa.Column("destinations", sa.Text(), nullable=True),
        sa.Column("price_from", sa.Numeric(precision=10, scale=2), nullable=True),
        sa.Column("currency", sa.String(length=3), nullable=True),
        sa.Column("data_quality", sa.String(length=20), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("source_url", sa.String(length=500), nullable=True),
        sa.Column("checked_on", sa.Date(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_operators_country_of_origin"), "operators", ["country_of_origin"], unique=False
    )
    op.create_index(op.f("ix_operators_slug"), "operators", ["slug"], unique=True)
    op.create_table(
        "spots",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("slug", sa.String(length=60), nullable=False),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("country", sa.String(length=100), nullable=False),
        sa.Column("country_code", sa.String(length=2), nullable=False),
        sa.Column("region", sa.String(length=200), nullable=True),
        sa.Column(
            "location",
            geoalchemy2.types.Geography(
                geometry_type="POINT",
                srid=4326,
                dimension=2,
                from_text="ST_GeogFromText",
                name="geography",
                nullable=False,
                spatial_index=False,
            ),
            nullable=False,
        ),
        sa.Column("has_iko_school", sa.Boolean(), nullable=False),
        sa.Column("best_months", postgresql.ARRAY(sa.SmallInteger()), nullable=False),
        sa.Column("wind_description", sa.String(length=300), nullable=True),
        sa.Column("water_types", postgresql.ARRAY(WATER_TYPE), nullable=False),
        sa.Column("levels", postgresql.ARRAY(LEVEL), nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("conditions_source", sa.String(length=300), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "idx_spots_location", "spots", ["location"], unique=False, postgresql_using="gist"
    )
    op.create_index(op.f("ix_spots_country_code"), "spots", ["country_code"], unique=False)
    op.create_index(op.f("ix_spots_slug"), "spots", ["slug"], unique=True)
    op.create_table(
        "reviews",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("spot_id", sa.Integer(), nullable=False),
        sa.Column("author_name", sa.String(length=100), nullable=False),
        sa.Column("rating", sa.SmallInteger(), nullable=False),
        sa.Column("level", LEVEL, nullable=True),
        sa.Column("month_visited", sa.SmallInteger(), nullable=True),
        sa.Column("title", sa.String(length=200), nullable=True),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column("embedding", pgvector.sqlalchemy.vector.VECTOR(dim=1024), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("month_visited IS NULL OR month_visited BETWEEN 1 AND 12"),
        sa.CheckConstraint("rating BETWEEN 1 AND 5"),
        sa.ForeignKeyConstraint(["spot_id"], ["spots.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_reviews_spot_id"), "reviews", ["spot_id"], unique=False)
    op.create_table(
        "schools",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("slug", sa.String(length=20), nullable=False),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("spot_id", sa.Integer(), nullable=False),
        sa.Column("iko_url", sa.String(length=500), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(["spot_id"], ["spots.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("slug"),
    )
    op.create_index(op.f("ix_schools_spot_id"), "schools", ["spot_id"], unique=False)
    op.create_table(
        "trips",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("operator_id", sa.Integer(), nullable=False),
        sa.Column("spot_id", sa.Integer(), nullable=True),
        sa.Column("title", sa.String(length=300), nullable=False),
        sa.Column("start_date", sa.Date(), nullable=True),
        sa.Column("end_date", sa.Date(), nullable=True),
        sa.Column("duration_days", sa.Integer(), nullable=True),
        sa.Column("price", sa.Numeric(precision=10, scale=2), nullable=True),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("level", LEVEL, nullable=True),
        sa.Column("includes", postgresql.ARRAY(sa.String(length=100)), nullable=False),
        sa.Column("source_url", sa.String(length=500), nullable=False),
        sa.Column("scraped_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint("end_date IS NULL OR start_date IS NULL OR end_date >= start_date"),
        sa.ForeignKeyConstraint(["operator_id"], ["operators.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["spot_id"], ["spots.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_trips_operator_id"), "trips", ["operator_id"], unique=False)
    op.create_index(op.f("ix_trips_price"), "trips", ["price"], unique=False)
    op.create_index(op.f("ix_trips_spot_id"), "trips", ["spot_id"], unique=False)
    op.create_index(op.f("ix_trips_start_date"), "trips", ["start_date"], unique=False)
    op.create_table(
        "wind_stats",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("spot_id", sa.Integer(), nullable=False),
        sa.Column("month", sa.SmallInteger(), nullable=False),
        sa.Column("avg_wind_knots", sa.Double(), nullable=True),
        sa.Column("avg_gust_knots", sa.Double(), nullable=True),
        sa.Column("kiteable_days_ratio", sa.Double(), nullable=True),
        sa.Column("dominant_direction_deg", sa.SmallInteger(), nullable=True),
        sa.Column("air_temp_c", sa.Double(), nullable=True),
        sa.Column("water_temp_c", sa.Double(), nullable=True),
        sa.Column("source", sa.String(length=100), nullable=True),
        sa.Column("period", sa.String(length=20), nullable=True),
        sa.CheckConstraint("month BETWEEN 1 AND 12"),
        sa.ForeignKeyConstraint(["spot_id"], ["spots.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("spot_id", "month"),
    )


def downgrade() -> None:
    op.drop_table("wind_stats")
    op.drop_index(op.f("ix_trips_start_date"), table_name="trips")
    op.drop_index(op.f("ix_trips_spot_id"), table_name="trips")
    op.drop_index(op.f("ix_trips_price"), table_name="trips")
    op.drop_index(op.f("ix_trips_operator_id"), table_name="trips")
    op.drop_table("trips")
    op.drop_index(op.f("ix_schools_spot_id"), table_name="schools")
    op.drop_table("schools")
    op.drop_index(op.f("ix_reviews_spot_id"), table_name="reviews")
    op.drop_table("reviews")
    op.drop_index(op.f("ix_spots_slug"), table_name="spots")
    op.drop_index(op.f("ix_spots_country_code"), table_name="spots")
    op.drop_index("idx_spots_location", table_name="spots", postgresql_using="gist")
    op.drop_table("spots")
    op.drop_index(op.f("ix_operators_slug"), table_name="operators")
    op.drop_index(op.f("ix_operators_country_of_origin"), table_name="operators")
    op.drop_table("operators")
    WATER_TYPE.drop(op.get_bind(), checkfirst=True)
    LEVEL.drop(op.get_bind(), checkfirst=True)
