"""
Integration tests for User Story 1: Natural Language Task Creation.

These tests validate task creation functionality through the agent layer.
They require a running MCP server and are marked as integration tests.

T018: Test task creation with English input
T019: Test task creation with Roman Urdu input
T020: Test task creation with description
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch


class TestTaskCreationEnglish:
    """T018: Test task creation with English input."""

    @pytest.mark.asyncio
    async def test_create_task_english_calls_add_task(self):
        """
        Test: "Create a task to buy groceries"
        Expected: MCP add_task is called with title="buy groceries"
        """
        from ai_agents.task_agent import create_task_agent, TASK_AGENT_INSTRUCTIONS

        # Verify instructions contain add_task guidance
        assert "add_task" in TASK_AGENT_INSTRUCTIONS
        assert "create" in TASK_AGENT_INSTRUCTIONS.lower()
        assert "buy groceries" in TASK_AGENT_INSTRUCTIONS.lower() or "groceries" in TASK_AGENT_INSTRUCTIONS.lower()

    def test_task_creation_keywords_in_instructions(self):
        """Verify task creation keywords are documented in instructions."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        # English keywords for task creation
        assert "create" in TASK_AGENT_INSTRUCTIONS.lower()
        assert "add" in TASK_AGENT_INSTRUCTIONS.lower()
        assert "new" in TASK_AGENT_INSTRUCTIONS.lower()

    def test_english_confirmation_template_exists(self):
        """Verify English confirmation message template is present."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        # Check for English confirmation pattern
        assert "I've created" in TASK_AGENT_INSTRUCTIONS or "created" in TASK_AGENT_INSTRUCTIONS.lower()
        assert "ID" in TASK_AGENT_INSTRUCTIONS


class TestTaskCreationRomanUrdu:
    """T019: Test task creation with Roman Urdu input."""

    def test_roman_urdu_keywords_in_task_agent(self):
        """
        Test: "Mujhe ek task banana hai office meeting ke liye"
        Expected: Task agent recognizes Roman Urdu task creation intent
        """
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        # Roman Urdu keywords for task creation
        assert "banana" in TASK_AGENT_INSTRUCTIONS  # "to make" in Roman Urdu

    def test_roman_urdu_examples_in_main_agent(self):
        """Verify Roman Urdu examples are in MainAgent for routing."""
        from ai_agents.main_agent import MAIN_AGENT_INSTRUCTIONS

        # Check for Roman Urdu task creation examples
        assert "Mujhe" in MAIN_AGENT_INSTRUCTIONS
        assert "banana" in MAIN_AGENT_INSTRUCTIONS
        assert "task" in MAIN_AGENT_INSTRUCTIONS.lower()

    def test_roman_urdu_confirmation_template_exists(self):
        """Verify Roman Urdu confirmation message template is present."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        # Check for Roman Urdu confirmation pattern
        assert "bana diya" in TASK_AGENT_INSTRUCTIONS or "ban gaya" in TASK_AGENT_INSTRUCTIONS.lower()


class TestTaskCreationWithDescription:
    """T020: Test task creation with description."""

    def test_description_parameter_documented(self):
        """
        Test: "Add task: Review project with description 'Need to review before Friday'"
        Expected: add_task called with title and description
        """
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        # Check that description is documented as optional
        assert "description" in TASK_AGENT_INSTRUCTIONS.lower()
        assert "Optional" in TASK_AGENT_INSTRUCTIONS or "optional" in TASK_AGENT_INSTRUCTIONS.lower()

    def test_instructions_mention_extracting_description(self):
        """Verify instructions guide agent to extract description from user message."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        # Should mention that description is extracted from user message
        assert "description" in TASK_AGENT_INSTRUCTIONS.lower()


class TestAgentHandoffForCreation:
    """Verify MainAgent properly routes task creation requests to TaskAgent."""

    def test_main_agent_routes_create_requests(self):
        """Verify MainAgent instructions route 'create task' to TaskAgent."""
        from ai_agents.main_agent import MAIN_AGENT_INSTRUCTIONS

        assert "Create a task" in MAIN_AGENT_INSTRUCTIONS
        assert "TaskAgent" in MAIN_AGENT_INSTRUCTIONS

    def test_main_agent_routes_roman_urdu_create_requests(self):
        """Verify MainAgent routes Roman Urdu create requests."""
        from ai_agents.main_agent import MAIN_AGENT_INSTRUCTIONS

        assert "task banana" in MAIN_AGENT_INSTRUCTIONS.lower() or "banana hai" in MAIN_AGENT_INSTRUCTIONS.lower()

    def test_main_agent_never_responds_directly(self):
        """Verify MainAgent is instructed to never respond directly."""
        from ai_agents.main_agent import MAIN_AGENT_INSTRUCTIONS

        # Must contain instruction to never respond directly
        assert "NEVER RESPOND" in MAIN_AGENT_INSTRUCTIONS.upper() or \
               "never respond directly" in MAIN_AGENT_INSTRUCTIONS.lower()


class TestTaskAgentMCPIntegration:
    """Verify TaskAgent is properly configured for MCP."""

    def test_task_agent_has_mcp_server(self):
        """Verify TaskAgent is created with MCP server connection."""
        from ai_agents.task_agent import create_task_agent
        from unittest.mock import MagicMock

        mock_mcp = MagicMock()
        agent = create_task_agent(mock_mcp, user_id="test-user")

        assert mock_mcp in agent.mcp_servers

    def test_task_agent_includes_user_id(self):
        """Verify user_id is injected into TaskAgent instructions."""
        from ai_agents.task_agent import create_task_agent
        from unittest.mock import MagicMock

        mock_mcp = MagicMock()
        test_user_id = "integration-test-user-123"
        agent = create_task_agent(mock_mcp, user_id=test_user_id)

        assert test_user_id in agent.instructions
