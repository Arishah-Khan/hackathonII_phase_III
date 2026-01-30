"""
MCP Tools package.

This module registers all MCP tools for task management operations.
Import this module to register all tools with the MCP server.
"""

# Import all tool modules to register them with the MCP server
# Tools are registered via @mcp.tool() decorator in each module
from mcp_server.tools.add_task import add_task
from mcp_server.tools.list_tasks import list_tasks
from mcp_server.tools.update_task import update_task
from mcp_server.tools.complete_task import complete_task
from mcp_server.tools.delete_task import delete_task

__all__ = [
    "add_task",
    "list_tasks",
    "update_task",
    "complete_task",
    "delete_task",
]
