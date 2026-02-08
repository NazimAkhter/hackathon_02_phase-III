"""
Database validation tests for MessageRole enum and schema integrity.

This test suite validates that the database schema is correctly configured,
particularly focusing on the MessageRole enum which was a source of errors.

Test Coverage:
- MessageRole enum exists in database
- MessageRole enum has correct values (user, assistant, system)
- Messages table uses MessageRole enum correctly
- JSONB column for tool_calls is properly configured
- Foreign key relationships are intact

Prerequisites:
- Database accessible and migrations applied
- DATABASE_URL configured in .env

Run with:
    pytest backend/tests/test_database_validation.py -v
"""

import pytest
from sqlmodel import Session, select, text
from sqlalchemy import inspect
from typing import List, Dict, Any

from backend.src.database import engine
from backend.src.models.message import Message, MessageRole
from backend.src.models.conversation import Conversation


@pytest.fixture
def db_session():
    """Fixture providing a database session."""
    with Session(engine) as session:
        yield session


# ============================================================================
# ENUM VALIDATION TESTS
# ============================================================================

def test_message_role_enum_exists_in_database(db_session: Session):
    """Test that MessageRole enum exists in PostgreSQL database."""
    print("\n[TEST] Verifying MessageRole enum exists in database")

    # Query PostgreSQL system catalog for enum type
    result = db_session.exec(
        text("""
            SELECT EXISTS (
                SELECT 1
                FROM pg_type
                WHERE typname = 'messagerole'
            ) AS enum_exists
        """)
    ).first()

    assert result[0] is True, "MessageRole enum does not exist in database"
    print("[TEST] ✓ MessageRole enum exists in database")


def test_message_role_enum_has_correct_values(db_session: Session):
    """Test that MessageRole enum has all required values."""
    print("\n[TEST] Verifying MessageRole enum values")

    # Query enum values from PostgreSQL
    result = db_session.exec(
        text("""
            SELECT enumlabel
            FROM pg_enum
            WHERE enumtypid = (
                SELECT oid
                FROM pg_type
                WHERE typname = 'messagerole'
            )
            ORDER BY enumsortorder
        """)
    ).all()

    enum_values = [row[0] for row in result]

    # Verify all required values exist
    required_values = {"user", "assistant", "system"}
    actual_values = set(enum_values)

    assert required_values == actual_values, \
        f"MessageRole enum values mismatch. Expected {required_values}, got {actual_values}"

    print(f"[TEST] ✓ MessageRole enum has correct values: {enum_values}")


def test_python_enum_matches_database_enum(db_session: Session):
    """Test that Python MessageRole enum matches database enum."""
    print("\n[TEST] Verifying Python enum matches database enum")

    # Get database enum values
    result = db_session.exec(
        text("""
            SELECT enumlabel
            FROM pg_enum
            WHERE enumtypid = (
                SELECT oid
                FROM pg_type
                WHERE typname = 'messagerole'
            )
        """)
    ).all()

    db_enum_values = {row[0] for row in result}

    # Get Python enum values
    python_enum_values = {role.value for role in MessageRole}

    assert db_enum_values == python_enum_values, \
        f"Python enum doesn't match database. DB: {db_enum_values}, Python: {python_enum_values}"

    print(f"[TEST] ✓ Python enum matches database enum")


# ============================================================================
# TABLE SCHEMA VALIDATION TESTS
# ============================================================================

def test_messages_table_exists(db_session: Session):
    """Test that messages table exists in database."""
    print("\n[TEST] Verifying messages table exists")

    inspector = inspect(engine)
    tables = inspector.get_table_names()

    assert "messages" in tables, "messages table does not exist in database"
    print("[TEST] ✓ messages table exists")


def test_messages_table_has_required_columns(db_session: Session):
    """Test that messages table has all required columns."""
    print("\n[TEST] Verifying messages table columns")

    inspector = inspect(engine)
    columns = inspector.get_columns("messages")
    column_names = {col["name"] for col in columns}

    required_columns = {
        "id",
        "conversation_id",
        "role",
        "content",
        "tool_calls",
        "created_at"
    }

    missing_columns = required_columns - column_names
    assert not missing_columns, \
        f"messages table missing required columns: {missing_columns}"

    print(f"[TEST] ✓ messages table has all required columns: {sorted(column_names)}")


def test_messages_role_column_uses_enum(db_session: Session):
    """Test that messages.role column uses MessageRole enum type."""
    print("\n[TEST] Verifying messages.role column uses enum type")

    inspector = inspect(engine)
    columns = inspector.get_columns("messages")

    role_column = next((col for col in columns if col["name"] == "role"), None)
    assert role_column is not None, "role column not found in messages table"

    # Check column type (should be enum)
    column_type = str(role_column["type"]).lower()
    assert "messagerole" in column_type or "enum" in column_type, \
        f"role column is not using enum type, got: {column_type}"

    print(f"[TEST] ✓ messages.role column uses enum type: {role_column['type']}")


def test_messages_tool_calls_column_is_jsonb(db_session: Session):
    """Test that messages.tool_calls column is JSONB type."""
    print("\n[TEST] Verifying messages.tool_calls column is JSONB")

    inspector = inspect(engine)
    columns = inspector.get_columns("messages")

    tool_calls_column = next((col for col in columns if col["name"] == "tool_calls"), None)
    assert tool_calls_column is not None, "tool_calls column not found in messages table"

    # Check column type (should be JSONB)
    column_type = str(tool_calls_column["type"]).upper()
    assert "JSONB" in column_type or "JSON" in column_type, \
        f"tool_calls column is not JSONB type, got: {column_type}"

    print(f"[TEST] ✓ messages.tool_calls column is JSONB type: {tool_calls_column['type']}")


def test_messages_foreign_key_to_conversations(db_session: Session):
    """Test that messages.conversation_id has foreign key to conversations.id."""
    print("\n[TEST] Verifying foreign key relationship")

    inspector = inspect(engine)
    foreign_keys = inspector.get_foreign_keys("messages")

    # Find foreign key for conversation_id
    conversation_fk = next(
        (fk for fk in foreign_keys if "conversation_id" in fk["constrained_columns"]),
        None
    )

    assert conversation_fk is not None, \
        "Foreign key constraint not found for messages.conversation_id"

    assert conversation_fk["referred_table"] == "conversations", \
        f"Foreign key points to wrong table: {conversation_fk['referred_table']}"

    assert "id" in conversation_fk["referred_columns"], \
        f"Foreign key points to wrong column: {conversation_fk['referred_columns']}"

    print(f"[TEST] ✓ Foreign key exists: messages.conversation_id → conversations.id")


# ============================================================================
# DATA INSERTION TESTS
# ============================================================================

def test_can_insert_message_with_all_roles(db_session: Session):
    """Test that messages can be inserted with all MessageRole values."""
    print("\n[TEST] Testing message insertion with all role types")

    from datetime import datetime
    from uuid import uuid4

    # Create test conversation
    test_conversation = Conversation(
        id=str(uuid4()),
        user_id=str(uuid4()),
        title="Test Conversation",
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    db_session.add(test_conversation)
    db_session.commit()

    # Test inserting messages with each role
    roles_tested = []
    for role in MessageRole:
        message = Message(
            id=str(uuid4()),
            conversation_id=test_conversation.id,
            role=role,
            content=f"Test message with role {role.value}",
            created_at=datetime.utcnow()
        )
        db_session.add(message)
        db_session.commit()
        db_session.refresh(message)

        # Verify message was inserted correctly
        assert message.role == role, f"Role mismatch for {role.value}"
        roles_tested.append(role.value)

    print(f"[TEST] ✓ Successfully inserted messages with all roles: {roles_tested}")

    # Cleanup
    db_session.exec(
        text(f"DELETE FROM messages WHERE conversation_id = '{test_conversation.id}'")
    )
    db_session.exec(
        text(f"DELETE FROM conversations WHERE id = '{test_conversation.id}'")
    )
    db_session.commit()


def test_can_insert_message_with_tool_calls_jsonb(db_session: Session):
    """Test that messages can store tool_calls as JSONB."""
    print("\n[TEST] Testing tool_calls JSONB storage")

    from datetime import datetime
    from uuid import uuid4

    # Create test conversation
    test_conversation = Conversation(
        id=str(uuid4()),
        user_id=str(uuid4()),
        title="Test Conversation",
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    db_session.add(test_conversation)
    db_session.commit()

    # Create message with tool_calls
    tool_calls_data = [
        {
            "tool": "add_task",
            "parameters": {"title": "Test Task", "priority": "high"},
            "result": {"success": True, "data": {"id": "123"}}
        }
    ]

    message = Message(
        id=str(uuid4()),
        conversation_id=test_conversation.id,
        role=MessageRole.ASSISTANT,
        content="I've added the task for you.",
        tool_calls=tool_calls_data,
        created_at=datetime.utcnow()
    )
    db_session.add(message)
    db_session.commit()
    db_session.refresh(message)

    # Verify tool_calls was stored correctly
    assert message.tool_calls is not None, "tool_calls is None"
    assert isinstance(message.tool_calls, (list, dict)), "tool_calls is not JSON-like"
    print(f"[TEST] ✓ tool_calls stored successfully as JSONB")

    # Cleanup
    db_session.exec(
        text(f"DELETE FROM messages WHERE conversation_id = '{test_conversation.id}'")
    )
    db_session.exec(
        text(f"DELETE FROM conversations WHERE id = '{test_conversation.id}'")
    )
    db_session.commit()


# ============================================================================
# QUERY TESTS
# ============================================================================

def test_can_query_messages_by_role(db_session: Session):
    """Test that messages can be queried by role enum."""
    print("\n[TEST] Testing query by role enum")

    from datetime import datetime
    from uuid import uuid4

    # Create test conversation
    test_conversation = Conversation(
        id=str(uuid4()),
        user_id=str(uuid4()),
        title="Test Conversation",
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    db_session.add(test_conversation)
    db_session.commit()

    # Insert messages with different roles
    user_message = Message(
        id=str(uuid4()),
        conversation_id=test_conversation.id,
        role=MessageRole.USER,
        content="User message",
        created_at=datetime.utcnow()
    )
    assistant_message = Message(
        id=str(uuid4()),
        conversation_id=test_conversation.id,
        role=MessageRole.ASSISTANT,
        content="Assistant message",
        created_at=datetime.utcnow()
    )
    db_session.add(user_message)
    db_session.add(assistant_message)
    db_session.commit()

    # Query for user messages only
    statement = select(Message).where(
        Message.conversation_id == test_conversation.id,
        Message.role == MessageRole.USER
    )
    user_messages = db_session.exec(statement).all()

    assert len(user_messages) == 1, f"Expected 1 user message, got {len(user_messages)}"
    assert user_messages[0].role == MessageRole.USER
    print(f"[TEST] ✓ Successfully queried messages by role enum")

    # Cleanup
    db_session.exec(
        text(f"DELETE FROM messages WHERE conversation_id = '{test_conversation.id}'")
    )
    db_session.exec(
        text(f"DELETE FROM conversations WHERE id = '{test_conversation.id}'")
    )
    db_session.commit()


if __name__ == "__main__":
    """Run database validation tests directly."""
    print("=" * 80)
    print("DATABASE SCHEMA VALIDATION TESTS")
    print("=" * 80)
    print("\nValidating MessageRole enum and schema integrity...\n")

    # Run tests with pytest
    pytest.main([__file__, "-v", "-s"])
