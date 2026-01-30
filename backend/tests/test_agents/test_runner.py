"""
Unit tests for agent runner module.

Tests runner execution, error handling, and configuration.
"""

import pytest
from unittest.mock import MagicMock, AsyncMock, patch
import asyncio


class TestRunnerConfiguration:
    """Tests for runner configuration and defaults."""

    def test_default_mcp_url(self):
        """Test that default MCP URL is set correctly."""
        from ai_agents.runner import DEFAULT_MCP_URL

        assert DEFAULT_MCP_URL == "http://localhost:8001/mcp"

    def test_default_max_turns(self):
        """Test that default max turns is set correctly."""
        from ai_agents.runner import DEFAULT_MAX_TURNS

        assert DEFAULT_MAX_TURNS == 10

    def test_connection_timeout(self):
        """Test that connection timeout is reasonable."""
        from ai_agents.runner import CONNECTION_TIMEOUT

        assert CONNECTION_TIMEOUT > 0
        assert CONNECTION_TIMEOUT <= 30  # Should not be too long

    def test_request_timeout(self):
        """Test that request timeout is reasonable."""
        from ai_agents.runner import REQUEST_TIMEOUT

        assert REQUEST_TIMEOUT > 0
        assert REQUEST_TIMEOUT <= 60  # Should not be too long


class TestRunAgentFunction:
    """Tests for the run_agent async function."""

    def test_run_agent_is_async(self):
        """Test that run_agent is an async function."""
        from ai_agents.runner import run_agent
        import asyncio

        assert asyncio.iscoroutinefunction(run_agent)

    def test_run_agent_requires_user_input(self):
        """Test that run_agent requires user_input parameter."""
        from ai_agents.runner import run_agent
        import inspect

        sig = inspect.signature(run_agent)
        params = list(sig.parameters.keys())

        assert "user_input" in params

    def test_run_agent_requires_user_id(self):
        """Test that run_agent requires user_id parameter."""
        from ai_agents.runner import run_agent
        import inspect

        sig = inspect.signature(run_agent)
        params = list(sig.parameters.keys())

        assert "user_id" in params

    def test_run_agent_has_optional_mcp_url(self):
        """Test that run_agent has optional mcp_url parameter."""
        from ai_agents.runner import run_agent
        import inspect

        sig = inspect.signature(run_agent)
        param = sig.parameters.get("mcp_url")

        assert param is not None
        assert param.default is None  # Optional with None default


class TestRunAgentSyncFunction:
    """Tests for the run_agent_sync synchronous wrapper."""

    def test_run_agent_sync_is_sync(self):
        """Test that run_agent_sync is a synchronous function."""
        from ai_agents.runner import run_agent_sync
        import asyncio

        assert not asyncio.iscoroutinefunction(run_agent_sync)

    def test_run_agent_sync_requires_user_input(self):
        """Test that run_agent_sync requires user_input parameter."""
        from ai_agents.runner import run_agent_sync
        import inspect

        sig = inspect.signature(run_agent_sync)
        params = list(sig.parameters.keys())

        assert "user_input" in params

    def test_run_agent_sync_requires_user_id(self):
        """Test that run_agent_sync requires user_id parameter."""
        from ai_agents.runner import run_agent_sync
        import inspect

        sig = inspect.signature(run_agent_sync)
        params = list(sig.parameters.keys())

        assert "user_id" in params

    def test_run_agent_sync_has_optional_mcp_url(self):
        """Test that run_agent_sync has optional mcp_url parameter."""
        from ai_agents.runner import run_agent_sync
        import inspect

        sig = inspect.signature(run_agent_sync)
        param = sig.parameters.get("mcp_url")

        assert param is not None
        assert param.default is None


class TestErrorHandling:
    """Tests for runner error handling behavior."""

    @pytest.mark.asyncio
    async def test_run_agent_handles_connection_error(self):
        """Test that run_agent handles connection errors gracefully."""
        from ai_agents.runner import run_agent

        # Mock to raise ConnectionError
        with patch('ai_agents.runner.MCPServerStreamableHttp') as mock_mcp:
            mock_mcp.side_effect = ConnectionError("Failed to connect")

            result = await run_agent(
                user_input="Create a task",
                user_id="test-user"
            )

            # Should return error message, not raise exception
            assert isinstance(result, str)
            assert "trouble" in result.lower() or "error" in result.lower() or "wrong" in result.lower()

    @pytest.mark.asyncio
    async def test_run_agent_handles_max_turns_exceeded(self):
        """Test that run_agent handles MaxTurnsExceeded gracefully."""
        from ai_agents.runner import run_agent
        from agents.exceptions import MaxTurnsExceeded

        with patch('ai_agents.runner.MCPServerStreamableHttp') as mock_mcp:
            mock_instance = AsyncMock()
            mock_mcp.return_value.__aenter__.return_value = mock_instance

            with patch('ai_agents.runner.Runner') as mock_runner:
                mock_runner.run = AsyncMock(side_effect=MaxTurnsExceeded("Too many turns"))

                result = await run_agent(
                    user_input="Create a task",
                    user_id="test-user"
                )

                # Should return error message, not raise exception
                assert isinstance(result, str)
                assert "trouble" in result.lower() or "simpler" in result.lower()

    @pytest.mark.asyncio
    async def test_run_agent_handles_generic_exception(self):
        """Test that run_agent handles unexpected exceptions gracefully."""
        from ai_agents.runner import run_agent

        with patch('ai_agents.runner.MCPServerStreamableHttp') as mock_mcp:
            mock_mcp.side_effect = Exception("Unexpected error")

            result = await run_agent(
                user_input="Create a task",
                user_id="test-user"
            )

            # Should return error message, not raise exception
            assert isinstance(result, str)
            assert "wrong" in result.lower() or "error" in result.lower() or "try again" in result.lower()


class TestStatelessDesign:
    """Tests verifying stateless design pattern."""

    def test_no_global_agent_state(self):
        """Test that runner module doesn't maintain global agent state."""
        import ai_agents.runner as runner_module

        # Check that there are no cached agents at module level
        module_vars = dir(runner_module)

        # Should not have variables that suggest cached agents
        cached_indicators = ['_cached_agent', '_agent_instance', 'AGENT', '_main_agent']
        for indicator in cached_indicators:
            assert indicator not in module_vars, f"Found potential cached state: {indicator}"
