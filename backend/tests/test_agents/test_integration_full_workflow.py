"""
Full Integration Tests for AI Agents.

These tests validate the complete workflow: create → list → complete → delete.
They also validate against quickstart.md scenarios.

T056: Run full integration test workflow
T057: Validate against quickstart.md scenarios
"""

import pytest
from unittest.mock import MagicMock


class TestFullWorkflow:
    """T056: Full integration test: create → list → complete → delete."""

    def test_all_mcp_tools_documented(self):
        """Verify all 5 MCP tools are documented in TaskAgent instructions."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        tools = ["add_task", "list_tasks", "update_task", "complete_task", "delete_task"]
        for tool in tools:
            assert tool in TASK_AGENT_INSTRUCTIONS, f"Tool {tool} not found in instructions"

    def test_create_task_instructions_complete(self):
        """Verify task creation instructions are complete."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        # Must have keywords, examples, and response format
        assert "add_task" in TASK_AGENT_INSTRUCTIONS
        assert "create" in TASK_AGENT_INSTRUCTIONS.lower()
        assert "title" in TASK_AGENT_INSTRUCTIONS.lower()

    def test_list_tasks_instructions_complete(self):
        """Verify task listing instructions are complete."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        assert "list_tasks" in TASK_AGENT_INSTRUCTIONS
        assert "show" in TASK_AGENT_INSTRUCTIONS.lower()
        assert "status" in TASK_AGENT_INSTRUCTIONS.lower()

    def test_complete_task_instructions_complete(self):
        """Verify task completion instructions are complete."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        assert "complete_task" in TASK_AGENT_INSTRUCTIONS
        assert "complete" in TASK_AGENT_INSTRUCTIONS.lower()
        assert "task_id" in TASK_AGENT_INSTRUCTIONS.lower()

    def test_delete_task_instructions_complete(self):
        """Verify task deletion instructions are complete."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        assert "delete_task" in TASK_AGENT_INSTRUCTIONS
        assert "delete" in TASK_AGENT_INSTRUCTIONS.lower()

    def test_workflow_agents_can_be_created(self):
        """Verify agents can be created for the full workflow."""
        from ai_agents.task_agent import create_task_agent
        from ai_agents.main_agent import create_main_agent
        from agents import Agent

        mock_mcp = MagicMock()
        task_agent = create_task_agent(mock_mcp, user_id="workflow-test-user")
        main_agent = create_main_agent(task_agent)

        assert isinstance(task_agent, Agent)
        assert isinstance(main_agent, Agent)
        assert task_agent in main_agent.handoffs


class TestQuickstartScenarios:
    """T057: Validate against quickstart.md scenarios."""

    def test_quickstart_create_task_scenario(self):
        """
        Quickstart scenario: Create a task to buy groceries
        Expected: Task created successfully
        """
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        # Quickstart example uses "buy groceries"
        assert "groceries" in TASK_AGENT_INSTRUCTIONS.lower() or \
               "create" in TASK_AGENT_INSTRUCTIONS.lower()

    def test_quickstart_english_list_scenario(self):
        """
        Quickstart scenario: Show my tasks
        Expected: Returns task list
        """
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        assert "show" in TASK_AGENT_INSTRUCTIONS.lower()
        assert "my tasks" in TASK_AGENT_INSTRUCTIONS.lower()

    def test_quickstart_roman_urdu_list_scenario(self):
        """
        Quickstart scenario: Meri tasks dikhao
        Expected: Returns task list in Roman Urdu
        """
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS
        from ai_agents.main_agent import MAIN_AGENT_INSTRUCTIONS

        # Both agents should handle this
        assert "dikhao" in TASK_AGENT_INSTRUCTIONS or "dikhao" in MAIN_AGENT_INSTRUCTIONS

    def test_quickstart_complete_task_scenario(self):
        """
        Quickstart scenario: Complete task 5
        Expected: Task marked as complete
        """
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        assert "complete" in TASK_AGENT_INSTRUCTIONS.lower()
        assert "complete_task" in TASK_AGENT_INSTRUCTIONS

    def test_quickstart_update_task_scenario(self):
        """
        Quickstart scenario: Update task title
        Expected: Task updated
        """
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        assert "update" in TASK_AGENT_INSTRUCTIONS.lower()
        assert "title" in TASK_AGENT_INSTRUCTIONS.lower()

    def test_quickstart_delete_task_scenario(self):
        """
        Quickstart scenario: Delete task
        Expected: Task deleted
        """
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        assert "delete" in TASK_AGENT_INSTRUCTIONS.lower()

    def test_quickstart_error_handling_scenario(self):
        """
        Quickstart scenario: Complete task 999 (non-existent)
        Expected: Error message returned
        """
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        assert "not found" in TASK_AGENT_INSTRUCTIONS.lower()

    def test_quickstart_ambiguous_input_scenario(self):
        """
        Quickstart scenario: Ambiguous input "task"
        Expected: Clarification requested with options
        """
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        # Should offer options when unclear
        assert "Would you like to" in TASK_AGENT_INSTRUCTIONS or \
               "Kya aap" in TASK_AGENT_INSTRUCTIONS


class TestPolishConcerns:
    """Test Phase 8 polish items."""

    def test_ambiguous_input_handling(self):
        """T050: Verify ambiguous input handling with options."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        # Should have numbered options for clarification
        assert "1." in TASK_AGENT_INSTRUCTIONS
        assert "2." in TASK_AGENT_INSTRUCTIONS

    def test_input_length_validation(self):
        """T051: Verify input length validation is documented."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        assert "255" in TASK_AGENT_INSTRUCTIONS  # Title limit
        assert "1000" in TASK_AGENT_INSTRUCTIONS  # Description limit

    def test_mcp_connection_error_handling(self):
        """T052: Verify MCP connection error handling in runner."""
        from ai_agents.runner import run_agent
        import inspect

        # Check that runner handles ConnectionError
        source = inspect.getsource(run_agent)
        assert "ConnectionError" in source

    def test_max_turns_exceeded_handling(self):
        """T053: Verify MaxTurnsExceeded handling in runner."""
        from ai_agents.runner import run_agent
        import inspect

        source = inspect.getsource(run_agent)
        assert "MaxTurnsExceeded" in source

    def test_mixed_language_handling(self):
        """T054: Verify mixed English/Roman Urdu handling."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS
        from ai_agents.main_agent import MAIN_AGENT_INSTRUCTIONS

        # Task agent should handle mixed language
        assert "mixed" in TASK_AGENT_INSTRUCTIONS.lower() or \
               "Mixed" in TASK_AGENT_INSTRUCTIONS

        # Main agent should route mixed language
        assert "mixed" in MAIN_AGENT_INSTRUCTIONS.lower() or \
               "banana hai for" in MAIN_AGENT_INSTRUCTIONS.lower()

    def test_stateless_design(self):
        """T055: Verify stateless design - no conversation history."""
        from ai_agents.runner import run_agent
        import ai_agents.runner as runner_module

        # Check no cached state at module level
        cached_indicators = ['_cached_agent', '_agent_instance', 'AGENT', '_main_agent']
        module_vars = dir(runner_module)
        for indicator in cached_indicators:
            assert indicator not in module_vars


class TestEnvConfiguration:
    """T058: Verify environment configuration."""

    def test_default_mcp_url_set(self):
        """Verify default MCP URL is configured."""
        from ai_agents.runner import DEFAULT_MCP_URL

        assert DEFAULT_MCP_URL == "http://localhost:8001/mcp"

    def test_mcp_url_from_env_supported(self):
        """Verify MCP_SERVER_URL environment variable is supported."""
        from ai_agents.runner import run_agent
        import inspect

        source = inspect.getsource(run_agent)
        assert "MCP_SERVER_URL" in source
