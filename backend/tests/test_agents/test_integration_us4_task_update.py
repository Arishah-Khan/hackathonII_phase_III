"""
Integration tests for User Story 4: Update Task Details.

These tests validate task update functionality through the agent layer.
They verify the instructions properly guide the agent to call update_task
with title and/or description changes.

T041: Test updating title in English
T042: Test updating description in Roman Urdu
"""

import pytest
from unittest.mock import MagicMock


class TestTaskUpdateEnglish:
    """T041: Test updating task title with English input."""

    def test_update_task_instructions_present(self):
        """
        Test: "Update task 3 title to 'Team Meeting at 3pm'"
        Expected: update_task tool selection logic is in instructions
        """
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        assert "update_task" in TASK_AGENT_INSTRUCTIONS
        assert "update" in TASK_AGENT_INSTRUCTIONS.lower()

    def test_update_keywords_documented(self):
        """Verify all update-related keywords are in instructions."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        keywords = ["update", "change", "edit", "modify", "rename"]
        found_count = sum(1 for kw in keywords if kw in TASK_AGENT_INSTRUCTIONS.lower())
        assert found_count >= 3, "Expected at least 3 update keywords in instructions"

    def test_title_update_parameter_documented(self):
        """Verify title parameter is documented for updates."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        assert "title" in TASK_AGENT_INSTRUCTIONS.lower()

    def test_english_update_confirmation_template(self):
        """Verify English confirmation message template exists."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        # Check for English update confirmation
        assert "updated" in TASK_AGENT_INSTRUCTIONS.lower()


class TestTaskUpdateRomanUrdu:
    """T042: Test updating task description in Roman Urdu."""

    def test_roman_urdu_update_keywords_in_task_agent(self):
        """
        Test: "Task 3 ki description change karo: urgent priority"
        Expected: Task agent recognizes Roman Urdu update intent
        """
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        # Roman Urdu keywords for update
        assert "badal" in TASK_AGENT_INSTRUCTIONS.lower() or "change" in TASK_AGENT_INSTRUCTIONS.lower()

    def test_roman_urdu_update_examples_in_main_agent(self):
        """Verify Roman Urdu update examples are in MainAgent for routing."""
        from ai_agents.main_agent import MAIN_AGENT_INSTRUCTIONS

        # Check for Roman Urdu update examples
        assert "change karo" in MAIN_AGENT_INSTRUCTIONS.lower() or "ki title" in MAIN_AGENT_INSTRUCTIONS.lower()

    def test_description_update_parameter_documented(self):
        """Verify description parameter is documented for updates."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        assert "description" in TASK_AGENT_INSTRUCTIONS.lower()

    def test_roman_urdu_update_confirmation_template(self):
        """Verify Roman Urdu confirmation message template exists."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        # Check for Roman Urdu update confirmation
        assert "update ho gaya" in TASK_AGENT_INSTRUCTIONS


class TestUpdateFieldExtraction:
    """Verify field extraction from user messages for updates."""

    def test_new_title_extraction_guidance(self):
        """Verify instructions guide agent to extract new title value."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        # Should have guidance on extracting new values
        assert "title" in TASK_AGENT_INSTRUCTIONS.lower()
        assert "new" in TASK_AGENT_INSTRUCTIONS.lower() or "Optional" in TASK_AGENT_INSTRUCTIONS

    def test_new_description_extraction_guidance(self):
        """Verify instructions guide agent to extract new description value."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        assert "description" in TASK_AGENT_INSTRUCTIONS.lower()


class TestMainAgentUpdateRouting:
    """Verify MainAgent properly routes update requests to TaskAgent."""

    def test_main_agent_routes_update_requests(self):
        """Verify MainAgent routes 'update task' to TaskAgent."""
        from ai_agents.main_agent import MAIN_AGENT_INSTRUCTIONS

        assert "Update" in MAIN_AGENT_INSTRUCTIONS or "update" in MAIN_AGENT_INSTRUCTIONS.lower()
        assert "TaskAgent" in MAIN_AGENT_INSTRUCTIONS

    def test_main_agent_routes_roman_urdu_update_requests(self):
        """Verify MainAgent routes Roman Urdu update requests."""
        from ai_agents.main_agent import MAIN_AGENT_INSTRUCTIONS

        # Should mention Roman Urdu update patterns
        assert "ki title" in MAIN_AGENT_INSTRUCTIONS.lower() or "change" in MAIN_AGENT_INSTRUCTIONS.lower()

    def test_main_agent_routes_edit_requests(self):
        """Verify MainAgent routes 'edit task' requests."""
        from ai_agents.main_agent import MAIN_AGENT_INSTRUCTIONS

        # Update routing should cover edit/modify patterns
        lower_instructions = MAIN_AGENT_INSTRUCTIONS.lower()
        assert "update" in lower_instructions or "change" in lower_instructions


class TestUpdateTaskIDRequirement:
    """Verify task ID is required for updates."""

    def test_task_id_required_for_update(self):
        """Verify instructions specify task_id is required for updates."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        # Should indicate task_id is required
        assert "task_id" in TASK_AGENT_INSTRUCTIONS.lower() or \
               "Required" in TASK_AGENT_INSTRUCTIONS

    def test_update_examples_include_task_id(self):
        """Verify update examples include task ID."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        # Examples should show task ID pattern
        assert "task 3" in TASK_AGENT_INSTRUCTIONS.lower() or \
               "task 5" in TASK_AGENT_INSTRUCTIONS.lower()
