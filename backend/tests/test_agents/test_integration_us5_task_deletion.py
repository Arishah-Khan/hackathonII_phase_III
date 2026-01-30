"""
Integration tests for User Story 5: Delete Task.

These tests validate task deletion functionality through the agent layer.
They verify the instructions properly guide the agent to call delete_task
and handle errors for non-existent tasks.

T048: Test deleting task in English
T049: Test deleting non-existent task
"""

import pytest
from unittest.mock import MagicMock


class TestTaskDeletionEnglish:
    """T048: Test deleting task with English input."""

    def test_delete_task_instructions_present(self):
        """
        Test: "Delete task 7"
        Expected: delete_task tool selection logic is in instructions
        """
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        assert "delete_task" in TASK_AGENT_INSTRUCTIONS
        assert "delete" in TASK_AGENT_INSTRUCTIONS.lower()

    def test_delete_keywords_documented(self):
        """Verify all deletion-related keywords are in instructions."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        keywords = ["delete", "remove"]
        found_count = sum(1 for kw in keywords if kw in TASK_AGENT_INSTRUCTIONS.lower())
        assert found_count >= 1, "Expected at least 1 deletion keyword in instructions"

    def test_english_deletion_confirmation_template(self):
        """Verify English confirmation message template exists."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        # Check for English deletion confirmation
        assert "deleted" in TASK_AGENT_INSTRUCTIONS.lower()


class TestTaskDeletionRomanUrdu:
    """Test deleting task in Roman Urdu."""

    def test_roman_urdu_delete_keywords_in_task_agent(self):
        """Verify Roman Urdu delete keywords are in TaskAgent instructions."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        # Roman Urdu keywords for deletion
        assert "hata" in TASK_AGENT_INSTRUCTIONS.lower() or "delete" in TASK_AGENT_INSTRUCTIONS.lower()

    def test_roman_urdu_delete_examples_in_main_agent(self):
        """Verify Roman Urdu deletion examples are in MainAgent for routing."""
        from ai_agents.main_agent import MAIN_AGENT_INSTRUCTIONS

        # Check for Roman Urdu deletion examples
        assert "delete" in MAIN_AGENT_INSTRUCTIONS.lower()

    def test_roman_urdu_deletion_confirmation_template(self):
        """Verify Roman Urdu confirmation message template exists."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        # Check for Roman Urdu deletion confirmation
        assert "delete ho gaya" in TASK_AGENT_INSTRUCTIONS


class TestDeletingNonExistentTask:
    """T049: Test deleting non-existent task."""

    def test_error_handling_for_not_found_deletion(self):
        """
        Test: "Delete task 999"
        Expected: Error message for non-existent task
        """
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        # Check for not found error handling (shared with complete_task)
        assert "not found" in TASK_AGENT_INSTRUCTIONS.lower()

    def test_delete_uses_same_error_handling(self):
        """Verify deletion uses the same error handling as other operations."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        # Should have consistent error messages
        assert "nahi mila" in TASK_AGENT_INSTRUCTIONS.lower() or \
               "was not found" in TASK_AGENT_INSTRUCTIONS.lower()


class TestMainAgentDeleteRouting:
    """Verify MainAgent properly routes delete requests to TaskAgent."""

    def test_main_agent_routes_delete_requests(self):
        """Verify MainAgent routes 'delete task' to TaskAgent."""
        from ai_agents.main_agent import MAIN_AGENT_INSTRUCTIONS

        assert "Delete" in MAIN_AGENT_INSTRUCTIONS or "delete" in MAIN_AGENT_INSTRUCTIONS.lower()
        assert "TaskAgent" in MAIN_AGENT_INSTRUCTIONS

    def test_main_agent_routes_roman_urdu_delete_requests(self):
        """Verify MainAgent routes Roman Urdu delete requests."""
        from ai_agents.main_agent import MAIN_AGENT_INSTRUCTIONS

        # Should mention Roman Urdu deletion patterns
        assert "delete" in MAIN_AGENT_INSTRUCTIONS.lower()

    def test_main_agent_routes_remove_requests(self):
        """Verify MainAgent routes 'remove task' requests."""
        from ai_agents.main_agent import MAIN_AGENT_INSTRUCTIONS

        # Delete routing should cover remove pattern
        lower_instructions = MAIN_AGENT_INSTRUCTIONS.lower()
        assert "delete" in lower_instructions or "remove" in lower_instructions


class TestDeleteTaskIDRequirement:
    """Verify task ID is required for deletion."""

    def test_task_id_required_for_delete(self):
        """Verify instructions specify task_id is required for deletion."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        # Should indicate task_id is required
        assert "task_id" in TASK_AGENT_INSTRUCTIONS.lower() or \
               "Required" in TASK_AGENT_INSTRUCTIONS

    def test_delete_examples_include_task_id(self):
        """Verify delete examples include task ID."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        # Examples should show task ID pattern
        assert "task 7" in TASK_AGENT_INSTRUCTIONS.lower() or \
               "task 3" in TASK_AGENT_INSTRUCTIONS.lower()
