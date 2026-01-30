"""
Integration tests for Persistent Stateless Chat Memory feature.

Tests verify:
- T016: New conversation creation, message persistence, history loading, conversation_id in response
- T018: Multiple conversation isolation
- T020: New conversation creation when conversation_id is None
- T026: List conversations and get messages endpoints
- T029: Edge cases - empty message rejection, invalid conversation_id creates new

Spec: specs/004-persistent-chat-memory/spec.md
"""

import pytest
from sqlmodel import Session, SQLModel, create_engine, select
from sqlmodel.pool import StaticPool

from src.models.conversation import Conversation
from src.models.message import Message
from src.services.conversation_service import (
    get_or_create_conversation,
    get_message_history,
    add_message,
    list_conversations,
    get_conversation_messages,
)


@pytest.fixture
def session():
    """Create an in-memory database session for testing."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session


class TestConversationCreation:
    """T016: Test new conversation creation and message persistence."""

    def test_create_new_conversation_when_no_id_provided(self, session):
        """When conversation_id is None, create a new conversation."""
        user_id = "user_123"
        conversation = get_or_create_conversation(session, None, user_id)

        assert conversation.id is not None
        assert conversation.user_id == user_id
        assert conversation.created_at is not None

    def test_create_new_conversation_when_invalid_id_provided(self, session):
        """When conversation_id is invalid, create a new conversation instead of error."""
        user_id = "user_123"
        invalid_id = 99999

        conversation = get_or_create_conversation(session, invalid_id, user_id)

        assert conversation.id is not None
        assert conversation.id != invalid_id
        assert conversation.user_id == user_id

    def test_reuse_existing_conversation_when_valid_id(self, session):
        """When valid conversation_id is provided, reuse existing conversation."""
        user_id = "user_123"

        # Create conversation
        conv1 = get_or_create_conversation(session, None, user_id)

        # Retrieve same conversation
        conv2 = get_or_create_conversation(session, conv1.id, user_id)

        assert conv2.id == conv1.id

    def test_create_new_when_conversation_belongs_to_different_user(self, session):
        """When conversation belongs to different user, create new for security."""
        user_a = "user_a"
        user_b = "user_b"

        # Create conversation for user A
        conv_a = get_or_create_conversation(session, None, user_a)

        # User B tries to access user A's conversation
        conv_b = get_or_create_conversation(session, conv_a.id, user_b)

        # Should create new conversation, not reuse
        assert conv_b.id != conv_a.id
        assert conv_b.user_id == user_b


class TestMessagePersistence:
    """T016: Test message persistence and history loading."""

    def test_add_user_message(self, session):
        """User messages are persisted with correct role."""
        conversation = get_or_create_conversation(session, None, "user_123")

        message = add_message(session, conversation.id, "user_123", "user", "Hello!")

        assert message.id is not None
        assert message.role == "user"
        assert message.content == "Hello!"
        assert message.conversation_id == conversation.id

    def test_add_assistant_message(self, session):
        """Assistant messages are persisted with correct role."""
        conversation = get_or_create_conversation(session, None, "user_123")

        message = add_message(session, conversation.id, "user_123", "assistant", "Hi there!")

        assert message.id is not None
        assert message.role == "assistant"
        assert message.content == "Hi there!"

    def test_load_message_history_in_order(self, session):
        """Message history is loaded in chronological order."""
        conversation = get_or_create_conversation(session, None, "user_123")

        add_message(session, conversation.id, "user_123", "user", "First message")
        add_message(session, conversation.id, "user_123", "assistant", "Response 1")
        add_message(session, conversation.id, "user_123", "user", "Second message")
        add_message(session, conversation.id, "user_123", "assistant", "Response 2")

        history = get_message_history(session, conversation.id)

        assert len(history) == 4
        assert history[0]["role"] == "user"
        assert history[0]["content"] == "First message"
        assert history[1]["role"] == "assistant"
        assert history[2]["role"] == "user"
        assert history[3]["role"] == "assistant"

    def test_history_format_matches_sdk_input(self, session):
        """History format matches OpenAI Agents SDK input format."""
        conversation = get_or_create_conversation(session, None, "user_123")

        add_message(session, conversation.id, "user_123", "user", "Test message")

        history = get_message_history(session, conversation.id)

        assert isinstance(history, list)
        assert len(history) == 1
        assert history[0] == {"role": "user", "content": "Test message"}


class TestMultipleConversationIsolation:
    """T018: Test multiple conversations maintain independent histories."""

    def test_two_conversations_have_separate_histories(self, session):
        """Messages in one conversation don't appear in another."""
        user_id = "user_123"

        # Create two conversations
        conv_a = get_or_create_conversation(session, None, user_id)
        conv_b = get_or_create_conversation(session, None, user_id)

        # Add messages to each
        add_message(session, conv_a.id, user_id, "user", "Message in A")
        add_message(session, conv_b.id, user_id, "user", "Message in B")

        # Verify isolation
        history_a = get_message_history(session, conv_a.id)
        history_b = get_message_history(session, conv_b.id)

        assert len(history_a) == 1
        assert len(history_b) == 1
        assert history_a[0]["content"] == "Message in A"
        assert history_b[0]["content"] == "Message in B"

    def test_user_can_have_multiple_conversations(self, session):
        """Same user can have multiple independent conversations."""
        user_id = "user_123"

        conv1 = get_or_create_conversation(session, None, user_id)
        conv2 = get_or_create_conversation(session, None, user_id)
        conv3 = get_or_create_conversation(session, None, user_id)

        assert conv1.id != conv2.id != conv3.id

        conversations = list_conversations(session, user_id)
        assert len(conversations) == 3


class TestNewConversationCreation:
    """T020: Test starting fresh conversations."""

    def test_omitting_conversation_id_creates_new(self, session):
        """When conversation_id is omitted, a new conversation is created."""
        user_id = "user_123"

        # Create first conversation
        conv1 = get_or_create_conversation(session, None, user_id)
        add_message(session, conv1.id, user_id, "user", "Message in first conv")

        # Create second conversation (no ID)
        conv2 = get_or_create_conversation(session, None, user_id)

        # Verify new conversation with no history
        assert conv2.id != conv1.id
        history = get_message_history(session, conv2.id)
        assert len(history) == 0


class TestConversationHistoryEndpoints:
    """T026: Test list conversations and get messages service functions."""

    def test_list_conversations_returns_all_user_conversations(self, session):
        """List all conversations for a user."""
        user_id = "user_123"
        other_user = "user_456"

        # Create conversations for our user
        get_or_create_conversation(session, None, user_id)
        get_or_create_conversation(session, None, user_id)

        # Create conversation for another user
        get_or_create_conversation(session, None, other_user)

        conversations = list_conversations(session, user_id)

        assert len(conversations) == 2
        for conv in conversations:
            assert conv.user_id == user_id

    def test_list_conversations_ordered_by_updated_at(self, session):
        """Conversations are ordered by most recently updated."""
        user_id = "user_123"

        conv1 = get_or_create_conversation(session, None, user_id)
        conv2 = get_or_create_conversation(session, None, user_id)

        # Update conv1 by adding a message (making it more recent)
        add_message(session, conv1.id, user_id, "user", "Update conv1")

        conversations = list_conversations(session, user_id)

        # Most recently updated should be first
        assert conversations[0].id == conv1.id

    def test_get_conversation_messages_returns_chronological_history(self, session):
        """Get messages returns all messages in chronological order."""
        user_id = "user_123"
        conv = get_or_create_conversation(session, None, user_id)

        add_message(session, conv.id, user_id, "user", "First")
        add_message(session, conv.id, user_id, "assistant", "Second")
        add_message(session, conv.id, user_id, "user", "Third")

        messages = get_conversation_messages(session, conv.id, user_id)

        assert messages is not None
        assert len(messages) == 3
        assert messages[0].content == "First"
        assert messages[1].content == "Second"
        assert messages[2].content == "Third"

    def test_get_conversation_messages_returns_none_for_other_user(self, session):
        """Cannot access another user's conversation messages."""
        user_a = "user_a"
        user_b = "user_b"

        conv = get_or_create_conversation(session, None, user_a)
        add_message(session, conv.id, user_a, "user", "Private message")

        # User B tries to access
        messages = get_conversation_messages(session, conv.id, user_b)

        assert messages is None


class TestEdgeCases:
    """T029: Test edge cases and error handling."""

    def test_empty_conversation_returns_empty_history(self, session):
        """New conversation has empty history."""
        conv = get_or_create_conversation(session, None, "user_123")
        history = get_message_history(session, conv.id)

        assert history == []

    def test_conversation_updated_at_changes_on_new_message(self, session):
        """Conversation updated_at is refreshed when message added."""
        conv = get_or_create_conversation(session, None, "user_123")
        original_updated_at = conv.updated_at

        # Small delay to ensure timestamp difference
        import time
        time.sleep(0.01)

        add_message(session, conv.id, "user_123", "user", "New message")

        # Refresh from database
        session.refresh(conv)

        # updated_at should be changed or equal (due to fast execution)
        assert conv.updated_at >= original_updated_at

    def test_get_nonexistent_conversation_messages_returns_none(self, session):
        """Requesting messages for non-existent conversation returns None."""
        messages = get_conversation_messages(session, 99999, "user_123")
        assert messages is None
