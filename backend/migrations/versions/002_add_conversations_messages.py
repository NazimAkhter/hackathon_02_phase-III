"""Add conversations and messages tables

Revision ID: 002
Revises: 001
Create Date: 2026-01-29 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '002'
down_revision: Union[str, None] = '001'  # Depends on tasks table
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create message_role enum type (only if it doesn't exist)
    op.execute("""
        DO $$ BEGIN
            CREATE TYPE message_role AS ENUM ('user', 'assistant', 'system');
        EXCEPTION
            WHEN duplicate_object THEN null;
        END $$;
    """)

    message_role_enum = postgresql.ENUM(
        'user', 'assistant', 'system',
        name='message_role',
        create_type=False  # Already created above
    )

    # Create conversations table
    op.create_table(
        'conversations',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('user_id', sa.String(), nullable=False),
        sa.Column('title', sa.String(length=200), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )

    # Create indexes for conversations table
    op.create_index('idx_conversations_user_id', 'conversations', ['user_id'])
    op.create_index(
        'idx_conversations_user_created',
        'conversations',
        ['user_id', sa.text('created_at DESC')]
    )

    # Create messages table
    op.create_table(
        'messages',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('conversation_id', sa.String(), nullable=False),
        sa.Column('role', message_role_enum, nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('tool_calls', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.ForeignKeyConstraint(['conversation_id'], ['conversations.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )

    # Create indexes for messages table
    op.create_index('idx_messages_conversation_id', 'messages', ['conversation_id'])
    op.create_index(
        'idx_messages_conversation_created',
        'messages',
        ['conversation_id', sa.text('created_at ASC')]
    )

    # Create trigger for auto-updating updated_at on conversations
    op.execute("""
        CREATE TRIGGER update_conversations_updated_at
        BEFORE UPDATE ON conversations
        FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
    """)


def downgrade() -> None:
    # Drop trigger
    op.execute("DROP TRIGGER IF EXISTS update_conversations_updated_at ON conversations")

    # Drop indexes for messages
    op.drop_index('idx_messages_conversation_created', table_name='messages')
    op.drop_index('idx_messages_conversation_id', table_name='messages')

    # Drop indexes for conversations
    op.drop_index('idx_conversations_user_created', table_name='conversations')
    op.drop_index('idx_conversations_user_id', table_name='conversations')

    # Drop tables (messages first due to foreign key dependency)
    op.drop_table('messages')
    op.drop_table('conversations')

    # Drop enum type
    message_role_enum = postgresql.ENUM(
        'user', 'assistant', 'system',
        name='message_role'
    )
    message_role_enum.drop(op.get_bind())
