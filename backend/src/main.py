import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Depends
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from src.db.database import create_db_and_tables, get_db_session
from src.dependencies.auth import jwt_auth_middleware, get_current_user_id
from src.services.conversation_service import (
    get_or_create_conversation,
    get_message_history,
    add_message,
    list_conversations,
    get_conversation_messages,
)
from src.schemas.chat import (
    ChatRequest,
    ChatResponse,
    ConversationList,
    ConversationSummary,
    MessageList,
    MessageItem,
)
from mcp_server import get_mcp_app, combined_lifespan
from src.routers.tasks import router as tasks_router

# ✅ IMPORT RUNNER FOR AGENT EXECUTION
from ai_agents.runner import run_agent_with_history

# --------------------------------------------------

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
load_dotenv()


@asynccontextmanager
async def base_lifespan(app: FastAPI):
    logger.info("Starting app, creating DB tables...")
    create_db_and_tables()
    yield
    logger.info("Shutting down app...")


lifespan = combined_lifespan(base_lifespan)

app = FastAPI(
    title="Todo Backend with AI Chatbot",
    version="1.0.0",
    lifespan=lifespan
)

# CORS - MUST be added before routes and other middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Auth middleware
app.middleware("http")(jwt_auth_middleware)

# MCP server
app.mount("/mcp", get_mcp_app())

# Tasks router
app.include_router(tasks_router, prefix="/api/my", tags=["tasks"])

# =====================================================
# ✅ AI CHAT ENDPOINT WITH PERSISTENT CONVERSATION MEMORY
# =====================================================

@app.post("/api/my/chat", response_model=ChatResponse)
async def chat(request: Request, user_id: str = Depends(get_current_user_id)):
    """Send a message and get AI response for the authenticated user."""
    print("=== CHAT ENDPOINT HIT ===", flush=True)
    print(f"User ID from JWT: {user_id}", flush=True)

    body = await request.json()
    user_message = body.get("message")
    conversation_id = body.get("conversation_id")

    # Validate message is not empty
    if not user_message or not user_message.strip():
        return JSONResponse(
            status_code=400,
            content={"detail": "Message is required"}
        )

    try:
        with get_db_session() as session:
            # Get or create conversation
            conversation = get_or_create_conversation(
                session, conversation_id, user_id
            )

            # Load message history
            history = get_message_history(session, conversation.id)

            # Add current user message to history for agent context
            history.append({"role": "user", "content": user_message})

            # Persist user message BEFORE agent call
            add_message(session, conversation.id, user_id, "user", user_message)

            # Call agent with full conversation history using the runner
            response_text = await run_agent_with_history(
                message_history=history,
                user_id=user_id
            )

            # Persist assistant response AFTER agent call
            add_message(session, conversation.id, user_id, "assistant", response_text)

            return ChatResponse(
                conversation_id=conversation.id,
                response=response_text
            )

    except Exception as e:
        import traceback
        logger.error(f"Chat error: {e}")
        logger.error(f"Full traceback: {traceback.format_exc()}")
        print(f"CHAT ERROR: {e}", flush=True)
        print(f"TRACEBACK: {traceback.format_exc()}", flush=True)
        return JSONResponse(
            status_code=500,
            content={"response": "Something went wrong. Please try again."}
        )


# =====================================================
# CONVERSATION HISTORY ENDPOINTS (User Story 5)
# =====================================================

@app.get("/api/my/conversations", response_model=ConversationList)
async def get_conversations(user_id: str = Depends(get_current_user_id)):
    """List all conversations for the authenticated user, ordered by most recently updated."""
    try:
        with get_db_session() as session:
            conversations = list_conversations(session, user_id)
            return ConversationList(
                conversations=[
                    ConversationSummary(
                        id=conv.id,
                        created_at=conv.created_at,
                        updated_at=conv.updated_at
                    )
                    for conv in conversations
                ]
            )
    except Exception as e:
        logger.error(f"Error listing conversations: {e}")
        return JSONResponse(
            status_code=500,
            content={"detail": "Failed to retrieve conversations"}
        )


@app.get("/api/my/conversations/{conversation_id}/messages", response_model=MessageList)
async def get_messages(conversation_id: int, user_id: str = Depends(get_current_user_id)):
    """Get all messages for a specific conversation for the authenticated user."""
    try:
        with get_db_session() as session:
            messages = get_conversation_messages(session, conversation_id, user_id)
            if messages is None:
                return JSONResponse(
                    status_code=404,
                    content={"detail": "Conversation not found"}
                )
            return MessageList(
                messages=[
                    MessageItem(
                        id=msg.id,
                        role=msg.role,
                        content=msg.content,
                        created_at=msg.created_at
                    )
                    for msg in messages
                ]
            )
    except Exception as e:
        logger.error(f"Error retrieving messages: {e}")
        return JSONResponse(
            status_code=500,
            content={"detail": "Failed to retrieve messages"}
        )


# =====================================================
# HEALTH & ROOT
# =====================================================

@app.get("/")
def root():
    return {"message": "Todo AI Backend running"}

@app.get("/test-log")
def test_log():
    print("=== TEST LOG WORKING ===", flush=True)
    return {"message": "Check terminal for log"}

@app.get("/health")
def health():
    return {"status": "healthy"}
