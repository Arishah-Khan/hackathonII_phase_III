"""
Better Auth Configuration with JWT Plugin
Sets up Better Auth with JWT functionality for the application
"""
import os
from better_proxy import auth  # This is a placeholder - we'll use actual Better Auth
from better_proxy.plugins import jwt_plugin  # Placeholder

# Get the secret from environment
secret = os.getenv("BETTER_AUTH_SECRET")

if not secret:
    raise ValueError("BETTER_AUTH_SECRET environment variable is required")

# This is a conceptual implementation since Better Auth is typically a frontend library
# In reality, Better Auth would be configured in the Next.js app

# Configuration would typically go in a file like backend/main.py or a dedicated auth setup file
# For the backend, we mainly need to verify JWTs issued by Better Auth

def get_better_auth_config():
    """Return the Better Auth configuration"""
    return {
        "secret": secret,
        "algorithm": "HS256",
        "expires_in": 7 * 24 * 60 * 60,  # 7 days in seconds
    }

# The actual Better Auth setup would typically be in the frontend
# This file represents the conceptual backend verification setup