"""Create the initial wanttokite schema.

Revision ID: 0001_initial
Revises:
"""

from alembic import op
import geoalchemy2
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None

trip_level = postgresql.ENUM(
    "beginner", "intermediate", "advanced", name="trip_level", create_type=False
)
water_type = postgresql.ENUM("flat", "chop", "waves", name="water_type", create_type=False)


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS postgis")
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    trip_level.create(op.get_bind(), checkfirst=True)
    water_type.create(op.get_bind(), checkfirst=True)

    op.create_table(
        "operators",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=200), nullable=False, unique=True),
        sa.Column("country_of_origin", sa.String(length=2), nullable=False),
        sa.Column("website", sa.String(length=2048)),
    )
    op.create_index("ix_operators_name", "operators", ["name"])

    op.create_table(
        "spots",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("country", sa.String(length=100), nullable=False),
        sa.Column("region", sa.String(length=200)),
        sa.Column(
            "location",
            geoalchemy2.Geometry(geometry_type="POINT", srid=4326, spatial_index=False),
            nullable=False,
        ),
        sa.Column("has_iko_school", sa.Boolean(), nullable=False),
        sa.Column("best_months", postgresql.ARRAY(sa.Integer()), nullable=False),
        sa.Column("water_type", water_type),
        sa.Column("notes", sa.Text()),
        sa.Column("coast_bearing_degrees", sa.Float()),
        sa.UniqueConstraint("name", "country", name="uq_spots_name_country"),
        sa.CheckConstraint(
            "coast_bearing_degrees IS NULL OR coast_bearing_degrees BETWEEN 0 AND 360",
            name="ck_spots_coast_bearing_degrees",
        ),
    )
    op.create_index("ix_spots_name", "spots", ["name"])
    op.create_index("idx_spots_location", "spots", ["location"], postgresql_using="gist")

    op.create_table(
        "trips",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("operator_id", sa.Integer(), nullable=False),
        sa.Column("spot_id", sa.Integer(), nullable=False),
        sa.Column("start_date", sa.Date(), nullable=False),
        sa.Column("end_date", sa.Date(), nullable=False),
        sa.Column("price", sa.Numeric(10, 2), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("level", trip_level, nullable=False),
        sa.Column("includes", sa.JSON(), nullable=False),
        sa.Column("source_url", sa.String(length=2048), nullable=False),
        sa.Column("scraped_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("end_date >= start_date", name="ck_trips_end_date"),
        sa.ForeignKeyConstraint(["operator_id"], ["operators.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["spot_id"], ["spots.id"], ondelete="CASCADE"),
    )

    op.create_table(
        "wind_stats",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("spot_id", sa.Integer(), nullable=False),
        sa.Column("month", sa.Integer(), nullable=False),
        sa.Column("avg_wind_knots", sa.Float()),
        sa.Column("pct_days_kiteable", sa.Float()),
        sa.Column("dominant_direction", sa.String(length=16)),
        sa.Column("avg_temp_air", sa.Float()),
        sa.Column("avg_temp_water", sa.Float()),
        sa.ForeignKeyConstraint(["spot_id"], ["spots.id"], ondelete="CASCADE"),
        sa.UniqueConstraint("spot_id", "month", name="uq_wind_stats_spot_month"),
    )
    op.create_index("ix_wind_stats_spot_id", "wind_stats", ["spot_id"])

    op.create_table(
        "reviews",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("spot_id", sa.Integer(), nullable=False),
        sa.Column("user", sa.String(length=200)),
        sa.Column("rating", sa.Integer(), nullable=False),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column("visited_month", sa.Integer()),
        sa.Column("level", trip_level),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("rating BETWEEN 1 AND 5", name="ck_reviews_rating"),
        sa.ForeignKeyConstraint(["spot_id"], ["spots.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_reviews_spot_id", "reviews", ["spot_id"])


def downgrade() -> None:
    op.drop_index("ix_reviews_spot_id", table_name="reviews")
    op.drop_table("reviews")
    op.drop_index("ix_wind_stats_spot_id", table_name="wind_stats")
    op.drop_table("wind_stats")
    op.drop_table("trips")
    op.drop_index("idx_spots_location", table_name="spots")
    op.drop_index("ix_spots_name", table_name="spots")
    op.drop_table("spots")
    op.drop_index("ix_operators_name", table_name="operators")
    op.drop_table("operators")
    water_type.drop(op.get_bind(), checkfirst=True)
    trip_level.drop(op.get_bind(), checkfirst=True)
