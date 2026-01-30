"""
Simple test script to verify the API endpoints work correctly.
"""
import asyncio
from httpx import AsyncClient
from src.main import app

async def test_api_endpoints():
    """
    Test the API endpoints to ensure they work correctly.
    """
    async with AsyncClient(app=app, base_url="http://testserver") as ac:
        # Test the root endpoint
        response = await ac.get("/")
        print(f"Root endpoint status: {response.status_code}")
        print(f"Root endpoint response: {response.json()}")

        # Test the health endpoint
        response = await ac.get("/health")
        print(f"Health endpoint status: {response.status_code}")
        print(f"Health endpoint response: {response.json()}")

        # Test creating a task (this will test database connectivity)
        # Note: This will fail without a proper user_id in the path, which is expected
        response = await ac.get("/api/testuser/tasks")
        print(f"Tasks endpoint status for test user: {response.status_code}")

if __name__ == "__main__":
    asyncio.run(test_api_endpoints())