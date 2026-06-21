"""add order status

Revision ID: d46f711ac2bc
Revises: 13d705c80a0d
Create Date: 2026-06-21 16:26:39.470271

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'd46f711ac2bc'
down_revision: Union[str, Sequence[str], None] = '13d705c80a0d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    with op.batch_alter_table("orders", recreate="always") as batch_op:
        batch_op.add_column(
            sa.Column(
                "status",
                sa.Enum(
                    "new",
                    "paid",
                    "cancelled",
                    name="order_status",
                    native_enum=False,
                    create_constraint=True,
                ),
                server_default="new",
                nullable=False,
            )
        )


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table("orders", recreate="always") as batch_op:
        batch_op.drop_column("status")
