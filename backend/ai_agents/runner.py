"""
Runner module for executing AI agents.

Provides async and sync functions to run the agent with MCP connection.
"""

import asyncio
import logging
import os
from typing import Optional, List, Dict

from agents import Agent, Runner
from agents.exceptions import MaxTurnsExceeded
from agents.mcp import MCPServerStreamableHttp, MCPServerStreamableHttpParams

from .config import model

logger = logging.getLogger(__name__)

# Configuration constants
# MCP server is mounted at /mcp on the main FastAPI app (default port 8001)
MCP_SERVER_PORT = os.getenv("MCP_SERVER_PORT", "8001")
DEFAULT_MCP_URL = f"http://localhost:{MCP_SERVER_PORT}/mcp/mcp"
DEFAULT_MAX_TURNS = 10


# Agent instructions (imported from their modules to avoid circular imports)
from .main_agent import MAIN_AGENT_INSTRUCTIONS
from .task_agent import TASK_AGENT_INSTRUCTIONS


async def run_agent_with_history(
    message_history: List[Dict[str, str]],
    user_id: str,
    mcp_url: Optional[str] = None
) -> str:
    """
    Run the AI agent with message history and proper MCP connection.

    Args:
        message_history: List of message dicts with 'role' and 'content'
        user_id: The authenticated user's ID
        mcp_url: Optional MCP server URL (defaults to DEFAULT_MCP_URL)

    Returns:
        str: The agent's response text
    """
    print(f"=== AGENT RUNNER CALLED ===", flush=True)
    print(f"User ID: {user_id}", flush=True)
    print(f"Message history: {message_history}", flush=True)
    url = mcp_url or DEFAULT_MCP_URL
    print(f"MCP URL: {url}", flush=True)
    logger.info(f"Connecting to MCP server at {url}")

    try:
        mcp_params = MCPServerStreamableHttpParams(url=url)
        async with MCPServerStreamableHttp(params=mcp_params, name="TaskMCPClient") as mcp_server:
            # Create TaskAgent with connected MCP server
            # Inject user_id into instructions
            task_instructions = TASK_AGENT_INSTRUCTIONS.replace("{user_id}", user_id)
            task_agent = Agent(
                name="TaskAgent",
                instructions=task_instructions,
                mcp_servers=[mcp_server],
                model=model,
            )

            # Create MainAgent with handoff to TaskAgent
            main_agent = Agent(
                name="MainAgent",
                instructions=MAIN_AGENT_INSTRUCTIONS,
                handoffs=[task_agent],
            )

            # Run the agent with message history
            result = await Runner.run(
                main_agent,
                message_history,
                context={"user_id": user_id},
                max_turns=DEFAULT_MAX_TURNS,
            )
            return result.final_output

    except ConnectionError as e:
        logger.error(f"MCP Connection error: {e}")
        return "I'm having trouble connecting to the task service. Please try again later."

    except MaxTurnsExceeded:
        logger.warning("Max turns exceeded")
        return "I'm having trouble processing this request. Could you try something simpler?"

    except Exception as e:
        import traceback
        logger.error(f"Unexpected error in run_agent: {e}")
        logger.error(f"Full traceback: {traceback.format_exc()}")
        print(f"AGENT ERROR: {e}", flush=True)
        print(f"AGENT TRACEBACK: {traceback.format_exc()}", flush=True)
        return "Something went wrong. Please try again."
