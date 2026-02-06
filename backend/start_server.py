#!/usr/bin/env python3
"""
Script to start the FastAPI backend server on port 8001 to match frontend configuration.
"""

from src.main import app

# This allows the script to be run directly or via uvicorn
if __name__ != "__main__":
    # When imported by uvicorn
    application = app
else:
    # When run directly
    import uvicorn
    uvicorn.run(
        "start_server:application",
        host="0.0.0.0",
        port=8001,  # Match frontend configuration
        reload=True,
        reload_dirs=["src"],
    )