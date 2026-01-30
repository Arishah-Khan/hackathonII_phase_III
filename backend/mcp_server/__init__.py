"""
MCP Server module for Task Tools.

This module provides MCP (Model Context Protocol) tools for task management,
enabling AI clients to interact with the task database.
"""

from mcp_server.server import mcp, get_mcp_app, combined_lifespan

__all__ = ["mcp", "get_mcp_app", "combined_lifespan"]
