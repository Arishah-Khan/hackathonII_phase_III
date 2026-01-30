"""
Unit tests for TaskAgent.

Tests agent creation and instruction validation.
"""

import pytest
from unittest.mock import MagicMock, AsyncMock

from agents import Agent
from agents.mcp import MCPServerStreamableHttp


class TestTaskAgentCreation:
    """Tests for TaskAgent creation and configuration."""

    def test_create_task_agent_returns_agent(self):
        """Test that create_task_agent returns an Agent instance."""
        # Import here to avoid import errors if module structure changes
        from ai_agents.task_agent import create_task_agent

        # Create mock MCP server
        mock_mcp_server = MagicMock(spec=MCPServerStreamableHttp)

        # Create agent
        agent = create_task_agent(mock_mcp_server, user_id="test-user-123")

        # Verify it's an Agent instance
        assert isinstance(agent, Agent)

    def test_create_task_agent_has_correct_name(self):
        """Test that TaskAgent has the correct name."""
        from ai_agents.task_agent import create_task_agent

        mock_mcp_server = MagicMock(spec=MCPServerStreamableHttp)
        agent = create_task_agent(mock_mcp_server, user_id="test-user-123")

        assert agent.name == "TaskAgent"

    def test_create_task_agent_has_mcp_server(self):
        """Test that TaskAgent is configured with MCP server."""
        from ai_agents.task_agent import create_task_agent

        mock_mcp_server = MagicMock(spec=MCPServerStreamableHttp)
        agent = create_task_agent(mock_mcp_server, user_id="test-user-123")

        assert mock_mcp_server in agent.mcp_servers

    def test_create_task_agent_includes_user_id_in_instructions(self):
        """Test that user_id is injected into TaskAgent instructions."""
        from ai_agents.task_agent import create_task_agent

        mock_mcp_server = MagicMock(spec=MCPServerStreamableHttp)
        test_user_id = "unique-test-user-456"
        agent = create_task_agent(mock_mcp_server, user_id=test_user_id)

        assert test_user_id in agent.instructions


class TestTaskAgentInstructions:
    """Tests for TaskAgent instruction content."""

    def test_instructions_contain_tool_guidance(self):
        """Test that instructions include MCP tool selection guidance."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        # Check for tool names
        assert "add_task" in TASK_AGENT_INSTRUCTIONS
        assert "list_tasks" in TASK_AGENT_INSTRUCTIONS
        assert "update_task" in TASK_AGENT_INSTRUCTIONS
        assert "complete_task" in TASK_AGENT_INSTRUCTIONS
        assert "delete_task" in TASK_AGENT_INSTRUCTIONS

    def test_instructions_contain_language_guidance(self):
        """Test that instructions include bilingual support."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        # Check for Roman Urdu keywords
        assert "Roman Urdu" in TASK_AGENT_INSTRUCTIONS
        assert "dikhao" in TASK_AGENT_INSTRUCTIONS
        assert "banana" in TASK_AGENT_INSTRUCTIONS

    def test_instructions_contain_error_handling(self):
        """Test that instructions include error handling guidance."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        assert "not found" in TASK_AGENT_INSTRUCTIONS.lower()
        assert "error" in TASK_AGENT_INSTRUCTIONS.lower()

    def test_instructions_contain_response_format(self):
        """Test that instructions include response format guidance."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        assert "RESPONSE FORMAT" in TASK_AGENT_INSTRUCTIONS
        assert "ENGLISH" in TASK_AGENT_INSTRUCTIONS.upper()
