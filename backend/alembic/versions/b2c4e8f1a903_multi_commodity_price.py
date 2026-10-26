"""multi_commodity_price

Revision ID: b2c4e8f1a903
Revises: 7547b8fc62e2
Create Date: 2026-09-06 18:00:00.000000
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "b2c4e8f1a903"
down_revision: Union[str, None] = "7547b8fc62e2"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

crop_category_enum = sa.Enum(
    "VEGETABLE",
    "FRUIT",
    "CEREAL",
    "PULSE",
    "SPICE",
    "OTHER",
    name="crop_category",
)


def upgrade() -> None:
    crop_category_enum.create(op.get_bind(), checkfirst=True)

    op.add_column(
        "market_prices",
        sa.Column("variety", sa.String(length=100), server_default="", nullable=False),
    )
    op.add_column(
        "market_prices",
        sa.Column("grade", sa.String(length=50), server_default="", nullable=False),
    )
    op.add_column(
        "market_prices",
        sa.Column("price_unit", sa.String(length=20), server_default="INR/quintal", nullable=False),
    )

    op.drop_constraint("uq_market_price_observation", "market_prices", type_="unique")
    op.create_unique_constraint(
        "uq_market_price_observation",
        "market_prices",
        ["crop_id", "market_id", "recorded_at", "source", "variety", "grade"],
    )

    op.execute(
        """
        UPDATE crops
        SET category = CASE
            WHEN lower(category) = 'vegetable' THEN 'VEGETABLE'
            WHEN lower(category) = 'fruit' THEN 'FRUIT'
            WHEN lower(category) = 'cereal' THEN 'CEREAL'
            WHEN lower(category) = 'pulse' THEN 'PULSE'
            WHEN lower(category) = 'spice' THEN 'SPICE'
            ELSE 'OTHER'
        END
        WHERE category IS NOT NULL
        """
    )

    op.execute(
        """
        ALTER TABLE crops
        ALTER COLUMN category TYPE crop_category
        USING category::crop_category
        """
    )


def downgrade() -> None:
    op.execute(
        """
        ALTER TABLE crops
        ALTER COLUMN category TYPE VARCHAR(100)
        USING category::text
        """
    )

    op.drop_constraint("uq_market_price_observation", "market_prices", type_="unique")
    op.create_unique_constraint(
        "uq_market_price_observation",
        "market_prices",
        ["crop_id", "market_id", "recorded_at", "source"],
    )

    op.drop_column("market_prices", "price_unit")
    op.drop_column("market_prices", "grade")
    op.drop_column("market_prices", "variety")

    crop_category_enum.drop(op.get_bind(), checkfirst=True)
