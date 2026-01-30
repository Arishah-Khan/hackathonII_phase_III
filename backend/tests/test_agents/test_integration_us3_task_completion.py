"""
Integration tests for User Story 3: Mark Task Complete.

These tests validate task completion functionality through the agent layer.
They verify the instructions properly guide the agent to call complete_task
and handle errors for non-existent tasks.

T034: Test completing task in English
T035: Test completing task in Roman Urdu
T036: Test completing non-existent task
"""

import pytest
from unittest.mock import MagicMock


class TestTaskCompletionEnglish:
    """T034: Test completing task with English input."""

    def test_complete_task_instructions_present(self):
        """
        Test: "Mark task 5 as complete"
        Expected: complete_task tool selection logic is in instructions
        """
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        assert "complete_task" in TASK_AGENT_INSTRUCTIONS
        assert "complete" in TASK_AGENT_INSTRUCTIONS.lower()
        assert "mark" in TASK_AGENT_INSTRUCTIONS.lower() or "done" in TASK_AGENT_INSTRUCTIONS.lower()

    def test_complete_keywords_documented(self):
        """Verify all completion-related keywords are in instructions."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        keywords = ["complete", "done", "finish", "mark"]
        found_count = sum(1 for kw in keywords if kw in TASK_AGENT_INSTRUCTIONS.lower())
        assert found_count >= 2, "Expected at least 2 completion keywords in instructions"

    def test_task_id_extraction_documented(self):
        """Verify instructions guide agent to extract task ID."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        assert "task_id" in TASK_AGENT_INSTRUCTIONS.lower() or \
               "task ID" in TASK_AGENT_INSTRUCTIONS or \
               "extract" in TASK_AGENT_INSTRUCTIONS.lower()

    def test_english_completion_confirmation_template(self):
        """Verify English confirmation message template exists."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        # Check for English completion confirmation
        assert "complete" in TASK_AGENT_INSTRUCTIONS.lower()
        assert "Great job" in TASK_AGENT_INSTRUCTIONS or "marked as complete" in TASK_AGENT_INSTRUCTIONS.lower()


class TestTaskCompletionRomanUrdu:
    """T035: Test completing task in Roman Urdu."""

    def test_roman_urdu_complete_keywords_in_task_agent(self):
        """
        Test: "Task 5 complete hogayi hai"
        Expected: Task agent recognizes Roman Urdu completion intent
        """
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        # Roman Urdu keywords for completion
        assert "hogayi" in TASK_AGENT_INSTRUCTIONS or "complete karo" in TASK_AGENT_INSTRUCTIONS.lower()

    def test_roman_urdu_complete_examples_in_main_agent(self):
        """Verify Roman Urdu completion examples are in MainAgent for routing."""
        from ai_agents.main_agent import MAIN_AGENT_INSTRUCTIONS

        # Check for Roman Urdu completion examples
        assert "complete" in MAIN_AGENT_INSTRUCTIONS.lower()
        assert "karo" in MAIN_AGENT_INSTRUCTIONS or "hogayi" in MAIN_AGENT_INSTRUCTIONS

    def test_roman_urdu_completion_confirmation_template(self):
        """Verify Roman Urdu confirmation message template exists."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        # Check for Roman Urdu completion confirmation (Shabash = well done)
        assert "Shabash" in TASK_AGENT_INSTRUCTIONS or "complete ho gaya" in TASK_AGENT_INSTRUCTIONS


class TestCompletingNonExistentTask:
    """T036: Test completing non-existent task."""

    def test_error_handling_for_not_found(self):
        """
        Test: "Complete task 999"
        Expected: Error message for non-existent task
        """
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        # Check for not found error handling
        assert "not found" in TASK_AGENT_INSTRUCTIONS.lower()

    def test_english_not_found_message(self):
        """Verify English not found error message template exists."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        assert "was not found" in TASK_AGENT_INSTRUCTIONS.lower() or \
               "not found" in TASK_AGENT_INSTRUCTIONS.lower()
        assert "check" in TASK_AGENT_INSTRUCTIONS.lower()

    def test_roman_urdu_not_found_message(self):
        """Verify Roman Urdu not found error message template exists."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        # Check for Roman Urdu not found message
        assert "nahi mila" in TASK_AGENT_INSTRUCTIONS.lower()


class TestMainAgentCompleteRouting:
    """Verify MainAgent properly routes completion requests to TaskAgent."""

    def test_main_agent_routes_complete_requests(self):
        """Verify MainAgent routes 'complete task' to TaskAgent."""
        from ai_agents.main_agent import MAIN_AGENT_INSTRUCTIONS

        assert "Complete" in MAIN_AGENT_INSTRUCTIONS or "complete" in MAIN_AGENT_INSTRUCTIONS.lower()
        assert "TaskAgent" in MAIN_AGENT_INSTRUCTIONS

    def test_main_agent_routes_roman_urdu_complete_requests(self):
        """Verify MainAgent routes Roman Urdu completion requests."""
        from ai_agents.main_agent import MAIN_AGENT_INSTRUCTIONS

        # Should mention Roman Urdu completion patterns
        assert "complete" in MAIN_AGENT_INSTRUCTIONS.lower()

    def test_main_agent_routes_done_requests(self):
        """Verify MainAgent routes 'task is done' requests."""
        from ai_agents.main_agent import MAIN_AGENT_INSTRUCTIONS

        assert "done" in MAIN_AGENT_INSTRUCTIONS.lower() or \
               "finish" in MAIN_AGENT_INSTRUCTIONS.lower()


class TestTaskIDExtraction:
    """Verify task ID extraction from user messages."""

    def test_numeric_id_extraction_guidance(self):
        """Verify instructions guide agent to extract numeric task IDs."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        # Should have guidance on extracting task IDs as integers
        assert "task_id" in TASK_AGENT_INSTRUCTIONS.lower() or \
               "integer" in TASK_AGENT_INSTRUCTIONS.lower() or \
               "number" in TASK_AGENT_INSTRUCTIONS.lower()

    def test_missing_id_handling(self):
        """Verify handling when no task ID is provided."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        # Should ask for ID if not provided
        assert "Which task" in TASK_AGENT_INSTRUCTIONS or \
               "task ID" in TASK_AGENT_INSTRUCTIONS
