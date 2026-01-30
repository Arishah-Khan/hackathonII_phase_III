"""
Unit tests for MainAgent.

Tests agent creation, handoff configuration, and instruction validation.
"""

import pytest
from unittest.mock import MagicMock

from agents import Agent  # From openai-agents SDK


class TestMainAgentCreation:
    """Tests for MainAgent creation and configuration."""

    def test_create_main_agent_returns_agent(self):
        """Test that create_main_agent returns an Agent instance."""
        from ai_agents.main_agent import create_main_agent

        # Create mock TaskAgent
        mock_task_agent = MagicMock(spec=Agent)
        mock_task_agent.name = "TaskAgent"

        # Create MainAgent
        agent = create_main_agent(mock_task_agent)

        assert isinstance(agent, Agent)

    def test_create_main_agent_has_correct_name(self):
        """Test that MainAgent has the correct name."""
        from ai_agents.main_agent import create_main_agent

        mock_task_agent = MagicMock(spec=Agent)
        mock_task_agent.name = "TaskAgent"

        agent = create_main_agent(mock_task_agent)

        assert agent.name == "MainAgent"

    def test_create_main_agent_has_handoff_to_task_agent(self):
        """Test that MainAgent is configured with TaskAgent handoff."""
        from ai_agents.main_agent import create_main_agent

        mock_task_agent = MagicMock(spec=Agent)
        mock_task_agent.name = "TaskAgent"

        agent = create_main_agent(mock_task_agent)

        assert mock_task_agent in agent.handoffs

    def test_create_main_agent_has_no_tools(self):
        """Test that MainAgent has no direct tools (only handoffs)."""
        from ai_agents.main_agent import create_main_agent

        mock_task_agent = MagicMock(spec=Agent)
        mock_task_agent.name = "TaskAgent"

        agent = create_main_agent(mock_task_agent)

        # MainAgent should not have direct tools
        assert not hasattr(agent, 'tools') or agent.tools is None or len(agent.tools) == 0


class TestMainAgentInstructions:
    """Tests for MainAgent instruction content."""

    def test_instructions_specify_no_direct_response(self):
        """Test that instructions tell agent not to respond directly."""
        from ai_agents.main_agent import MAIN_AGENT_INSTRUCTIONS

        assert "NEVER respond" in MAIN_AGENT_INSTRUCTIONS.upper() or \
               "never respond" in MAIN_AGENT_INSTRUCTIONS.lower()

    def test_instructions_specify_handoff(self):
        """Test that instructions mention handoff to TaskAgent."""
        from ai_agents.main_agent import MAIN_AGENT_INSTRUCTIONS

        assert "TaskAgent" in MAIN_AGENT_INSTRUCTIONS
        assert "hand off" in MAIN_AGENT_INSTRUCTIONS.lower() or \
               "handoff" in MAIN_AGENT_INSTRUCTIONS.lower()

    def test_instructions_contain_language_detection(self):
        """Test that instructions include language detection guidance."""
        from ai_agents.main_agent import MAIN_AGENT_INSTRUCTIONS

        assert "ENGLISH" in MAIN_AGENT_INSTRUCTIONS.upper()
        assert "Roman Urdu" in MAIN_AGENT_INSTRUCTIONS

    def test_instructions_contain_roman_urdu_examples(self):
        """Test that instructions include Roman Urdu examples."""
        from ai_agents.main_agent import MAIN_AGENT_INSTRUCTIONS

        # Check for common Roman Urdu phrases
        assert "Mujhe" in MAIN_AGENT_INSTRUCTIONS
        assert "dikhao" in MAIN_AGENT_INSTRUCTIONS
        assert "karo" in MAIN_AGENT_INSTRUCTIONS

    def test_instructions_contain_english_examples(self):
        """Test that instructions include English examples."""
        from ai_agents.main_agent import MAIN_AGENT_INSTRUCTIONS

        assert "Create a task" in MAIN_AGENT_INSTRUCTIONS
        assert "Show" in MAIN_AGENT_INSTRUCTIONS


class TestMainAgentHandoffBehavior:
    """Tests for MainAgent handoff behavior specifications."""

    def test_instructions_cover_all_task_operations(self):
        """Test that instructions cover all CRUD operations for handoff."""
        from ai_agents.main_agent import MAIN_AGENT_INSTRUCTIONS

        # Should mention all operation types
        assert "Create" in MAIN_AGENT_INSTRUCTIONS or "create" in MAIN_AGENT_INSTRUCTIONS
        assert "Show" in MAIN_AGENT_INSTRUCTIONS or "list" in MAIN_AGENT_INSTRUCTIONS
        assert "Complete" in MAIN_AGENT_INSTRUCTIONS or "complete" in MAIN_AGENT_INSTRUCTIONS
        assert "Update" in MAIN_AGENT_INSTRUCTIONS or "update" in MAIN_AGENT_INSTRUCTIONS
        assert "Delete" in MAIN_AGENT_INSTRUCTIONS or "delete" in MAIN_AGENT_INSTRUCTIONS
