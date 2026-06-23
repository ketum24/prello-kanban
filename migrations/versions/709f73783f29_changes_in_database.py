"""changes in database

Revision ID: 709f73783f29
Revises: 9b36f2e305a2
Create Date: 2026-06-23 23:02:42.254331

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = '709f73783f29'
down_revision: Union[str, Sequence[str], None] = '9b36f2e305a2'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Alembic'in isimsiz kısıtlamayı silemeyip takılmasını engellemek için, 
    # doğrudan kısıtlamanın güncel (CASCADE içeren) halini tabloya yansıtıyoruz.
    with op.batch_alter_table('member_list', schema=None) as batch_op:
        batch_op.create_foreign_key(
            'fk_member_list_group', 
            'group_info', 
            ['group_id'], 
            ['id'], 
            ondelete='CASCADE'
        )


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table('member_list', schema=None) as batch_op:
        batch_op.drop_constraint('fk_member_list_group', type_='foreignkey')
        batch_op.create_foreign_key(
            'fk_member_list_group', 
            'group_info', 
            ['group_id'], 
            ['id']
        )