"""
MCP Server setup for Task Tools.

This module creates the FastMCP server instance and provides utilities
for integrating with the existing FastAPI application.
"""

from typing import Callable
from contextlib import asynccontextmanager
from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.server import TransportSecuritySettings

# Configure transport security to allow localhost access
# Disable DNS rebinding protection for local development (allows localhost:port Host headers)
transport_security = TransportSecuritySettings(
    enable_dns_rebinding_protection=False,
    allowed_origins=["*"],  # Allow all origins for development
)

# Create the FastMCP server instance with stateless HTTP configuration
mcp = FastMCP(
    "Task Tools",
    stateless_http=True,
    json_response=True,
    transport_security=transport_security,
)


# Global reference to store the MCP app for lifespan management
_mcp_app = None


def get_mcp_app():
    """
    Get the MCP HTTP application (singleton).

    Returns:
        An ASGI application that can be mounted on FastAPI.
        The MCP endpoint will be at the mount path (e.g., /mcp/mcp when mounted at /mcp).
    """
    global _mcp_app
    if _mcp_app is None:
        _mcp_app = mcp.streamable_http_app()
    return _mcp_app


def combined_lifespan(existing_lifespan: Callable):
    """
    Create a combined lifespan that merges existing FastAPI lifespan
    with MCP server lifespan.

    Args:
        existing_lifespan: The existing FastAPI lifespan context manager.

    Returns:
        A new async context manager that combines both lifespans.
    """
    @asynccontextmanager
    async def lifespan(app):
        # Get the MCP app's lifespan handler
        mcp_app = get_mcp_app()
        mcp_lifespan = mcp_app.router.lifespan_context

        # Run both lifespans
        async with existing_lifespan(app):
            async with mcp_lifespan(mcp_app):
                yield

    return lifespan


# Import tools to register them with the MCP server
# This must be done after mcp is created
# Note: Import happens at module load time when tools are implemented
from mcp_server import tools  # noqa: F401, E402
