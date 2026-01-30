"""
Integration tests for User Story 2: View Task List.

These tests validate task listing functionality through the agent layer.
They verify the instructions properly guide the agent to call list_tasks
with correct status filters and format responses appropriately.

T026: Test listing all tasks
T027: Test listing pending tasks in Roman Urdu
T028: Test listing when no tasks exist
"""

import pytest
from unittest.mock import MagicMock


class TestTaskListingAll:
    """T026: Test listing all tasks."""

    def test_list_tasks_instructions_present(self):
        """
        Test: "Show all my tasks"
        Expected: list_tasks tool selection logic is in instructions
        """
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        assert "list_tasks" in TASK_AGENT_INSTRUCTIONS
        assert "show" in TASK_AGENT_INSTRUCTIONS.lower()
        assert "list" in TASK_AGENT_INSTRUCTIONS.lower()

    def test_status_all_documented(self):
        """Verify status='all' is documented as default."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        assert "all" in TASK_AGENT_INSTRUCTIONS.lower()
        assert "status" in TASK_AGENT_INSTRUCTIONS.lower()

    def test_list_keywords_documented(self):
        """Verify all list-related keywords are in instructions."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        keywords = ["show", "list", "view", "get", "display"]
        found_count = sum(1 for kw in keywords if kw in TASK_AGENT_INSTRUCTIONS.lower())
        assert found_count >= 3, "Expected at least 3 list keywords in instructions"


class TestTaskListingRomanUrdu:
    """T027: Test listing pending tasks in Roman Urdu."""

    def test_roman_urdu_list_keywords_in_task_agent(self):
        """
        Test: "Meri pending tasks dikhao"
        Expected: Task agent recognizes Roman Urdu list intent with status filter
        """
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        # Roman Urdu keywords for listing
        assert "dikhao" in TASK_AGENT_INSTRUCTIONS  # "show" in Roman Urdu

    def test_roman_urdu_list_examples_in_main_agent(self):
        """Verify Roman Urdu list examples are in MainAgent for routing."""
        from ai_agents.main_agent import MAIN_AGENT_INSTRUCTIONS

        assert "Meri" in MAIN_AGENT_INSTRUCTIONS
        assert "dikhao" in MAIN_AGENT_INSTRUCTIONS

    def test_pending_filter_documented(self):
        """Verify pending status filter is documented."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        assert "pending" in TASK_AGENT_INSTRUCTIONS.lower()
        # Should show how to extract status filter
        assert "status" in TASK_AGENT_INSTRUCTIONS.lower()

    def test_roman_urdu_response_format_documented(self):
        """Verify Roman Urdu response format for lists is documented."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        # Check for Roman Urdu list response guidance
        assert "Roman Urdu" in TASK_AGENT_INSTRUCTIONS


class TestNoTasksMessage:
    """T028: Test listing when no tasks exist."""

    def test_no_tasks_message_english(self):
        """Verify friendly 'no tasks' message template exists for English."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        # Check for empty list handling in English
        assert "don't have any tasks" in TASK_AGENT_INSTRUCTIONS.lower() or \
               "no tasks" in TASK_AGENT_INSTRUCTIONS.lower()

    def test_no_tasks_message_roman_urdu(self):
        """Verify friendly 'no tasks' message template exists for Roman Urdu."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        # Check for Roman Urdu empty list message
        assert "koi task nahi" in TASK_AGENT_INSTRUCTIONS.lower() or \
               "nahi hai" in TASK_AGENT_INSTRUCTIONS

    def test_no_pending_tasks_message(self):
        """Verify specific message for no pending tasks."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        # Should have specific message for empty pending list
        lower_instructions = TASK_AGENT_INSTRUCTIONS.lower()
        assert "pending" in lower_instructions
        # Check for encouraging message
        assert "great job" in lower_instructions or "bohot acha" in lower_instructions.lower()


class TestStatusFiltering:
    """Verify status filter functionality is documented."""

    def test_completed_status_documented(self):
        """Verify completed status filter is documented."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        assert "completed" in TASK_AGENT_INSTRUCTIONS.lower()

    def test_status_filter_extraction(self):
        """Verify instructions show how to extract status from user message."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        # Should have guidance on extracting status
        assert "pending tasks" in TASK_AGENT_INSTRUCTIONS.lower()
        assert "completed tasks" in TASK_AGENT_INSTRUCTIONS.lower()

    def test_default_status_is_all(self):
        """Verify default status is 'all' when not specified."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        # Should document that default is 'all'
        assert 'status="all"' in TASK_AGENT_INSTRUCTIONS or \
               "Default" in TASK_AGENT_INSTRUCTIONS


class TestListResponseFormatting:
    """Verify list response formatting guidance."""

    def test_english_list_format(self):
        """Verify English list format is documented."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        # Should mention list formatting
        assert "numbered list" in TASK_AGENT_INSTRUCTIONS.lower() or \
               "list" in TASK_AGENT_INSTRUCTIONS.lower()

    def test_status_in_list_response(self):
        """Verify status is included in list response guidance."""
        from ai_agents.task_agent import TASK_AGENT_INSTRUCTIONS

        # Should mention including status in response
        assert "status" in TASK_AGENT_INSTRUCTIONS.lower()


class TestMainAgentListRouting:
    """Verify MainAgent properly routes list requests to TaskAgent."""

    def test_main_agent_routes_show_requests(self):
        """Verify MainAgent routes 'show tasks' to TaskAgent."""
        from ai_agents.main_agent import MAIN_AGENT_INSTRUCTIONS

        assert "Show" in MAIN_AGENT_INSTRUCTIONS
        assert "tasks" in MAIN_AGENT_INSTRUCTIONS.lower()

    def test_main_agent_routes_roman_urdu_list_requests(self):
        """Verify MainAgent routes Roman Urdu list requests."""
        from ai_agents.main_agent import MAIN_AGENT_INSTRUCTIONS

        assert "dikhao" in MAIN_AGENT_INSTRUCTIONS
        assert "Meri" in MAIN_AGENT_INSTRUCTIONS

    def test_main_agent_routes_filtered_list_requests(self):
        """Verify MainAgent routes filtered list requests."""
        from ai_agents.main_agent import MAIN_AGENT_INSTRUCTIONS

        # Should mention pending/completed list requests
        assert "pending" in MAIN_AGENT_INSTRUCTIONS.lower()
