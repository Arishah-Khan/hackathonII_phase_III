import logging
from sqlmodel import Session, select
from typing import Optional, List, Dict
from datetime import datetime, timezone

from src.models.conversation import Conversation
from src.models.message import Message

logger = logging.getLogger(__name__)


def get_or_create_conversation(
    session: Session,
    conversation_id: Optional[int],
    user_id: str
) -> Conversation:
    """
    Get existing conversation if valid for user, otherwise create new one.

    Args:
        session: Database session
        conversation_id: Optional existing conversation ID
        user_id: User ID who owns the conversation

    Returns:
        Conversation object (existing or newly created)
    """
    if conversation_id is not None:
        conversation = session.get(Conversation, conversation_id)
        if conversation and conversation.user_id == user_id:
            logger.info(f"Found existing conversation {conversation_id} for user {user_id}")
            return conversation
        logger.info(f"Conversation {conversation_id} not found or doesn't belong to user {user_id}")

    # Create new conversation
    conversation = Conversation(user_id=user_id)
    session.add(conversation)
    session.commit()
    session.refresh(conversation)
    logger.info(f"Created new conversation {conversation.id} for user {user_id}")
    return conversation


def get_message_history(
    session: Session,
    conversation_id: int
) -> List[Dict[str, str]]:
    """
    Load message history formatted for OpenAI Agents SDK.

    Args:
        session: Database session
        conversation_id: Conversation ID to load history for

    Returns:
        List of message dicts with 'role' and 'content' keys
    """
    statement = select(Message).where(
        Message.conversation_id == conversation_id
    ).order_by(Message.created_at)

    messages = session.exec(statement).all()
    history = [{"role": m.role, "content": m.content} for m in messages]
    logger.info(f"Loaded {len(history)} messages for conversation {conversation_id}")
    return history


def add_message(
    session: Session,
    conversation_id: int,
    user_id: str,
    role: str,
    content: str
) -> Message:
    """
    Add a message to a conversation and update the conversation timestamp.

    Args:
        session: Database session
        conversation_id: ID of the conversation
        user_id: User ID who owns the message
        role: Message role ('user' or 'assistant')
        content: Message content

    Returns:
        Created Message object
    """
    message = Message(
        conversation_id=conversation_id,
        user_id=user_id,
        role=role,
        content=content
    )
    session.add(message)

    # Update conversation timestamp
    conversation = session.get(Conversation, conversation_id)
    if conversation:
        conversation.updated_at = datetime.now(timezone.utc)

    session.commit()
    session.refresh(message)
    logger.info(f"Added {role} message to conversation {conversation_id}")
    return message


def list_conversations(
    session: Session,
    user_id: str
) -> List[Conversation]:
    """
    List all conversations for a user, ordered by most recently updated.

    Args:
        session: Database session
        user_id: User ID to list conversations for

    Returns:
        List of Conversation objects
    """
    statement = select(Conversation).where(
        Conversation.user_id == user_id
    ).order_by(Conversation.updated_at.desc())

    conversations = session.exec(statement).all()
    logger.info(f"Found {len(conversations)} conversations for user {user_id}")
    return list(conversations)


def get_conversation_messages(
    session: Session,
    conversation_id: int,
    user_id: str
) -> Optional[List[Message]]:
    """
    Get all messages for a specific conversation if it belongs to the user.

    Args:
        session: Database session
        conversation_id: Conversation ID to get messages for
        user_id: User ID who should own the conversation

    Returns:
        List of Message objects, or None if conversation not found/unauthorized
    """
    conversation = session.get(Conversation, conversation_id)
    if not conversation or conversation.user_id != user_id:
        logger.warning(f"Conversation {conversation_id} not found or doesn't belong to user {user_id}")
        return None

    statement = select(Message).where(
        Message.conversation_id == conversation_id
    ).order_by(Message.created_at)

    messages = session.exec(statement).all()
    logger.info(f"Retrieved {len(messages)} messages for conversation {conversation_id}")
    return list(messages)
