"""
AI Agents module for task management chatbot.

This module provides AI-powered agents that process natural language
task requests in English and Roman Urdu, delegating operations to
MCP tools for task CRUD operations.

Usage:
    from ai_agents import run_agent_with_history

    # Async with message history
    response = await run_agent_with_history(
        message_history=[{"role": "user", "content": "Create a task to buy milk"}],
        user_id="123"
    )
"""

from .runner import run_agent_with_history

__all__ = [
    "run_agent_with_history",
]
