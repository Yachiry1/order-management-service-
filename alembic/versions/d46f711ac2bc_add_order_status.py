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
    status_column = sa.Column(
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
    if op.get_bind().dialect.name == "sqlite":
        with op.batch_alter_table("orders", recreate="always") as batch_op:
            batch_op.add_column(status_column)
    else:
        op.add_column("orders", status_column)


def downgrade() -> None:
    """Downgrade schema."""
    if op.get_bind().dialect.name == "sqlite":
        with op.batch_alter_table("orders", recreate="always") as batch_op:
            batch_op.drop_column("status")
    else:
        op.drop_column("orders", "status")
