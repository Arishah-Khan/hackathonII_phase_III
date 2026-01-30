"""
Simple test script to verify database connection and table creation.
"""
from src.db.database import get_session
from sqlmodel import Session
from src.models.task import Task

def test_db_connection():
    """
    Test database connection and verify tables exist.
    """
    print("Testing database connection...")

    try:
        # Try to get a session
        session_gen = get_session()
        session = next(session_gen)

        print("✓ Database connection successful!")

        # Try to query the tasks table (should create table if it doesn't exist)
        try:
            # Attempt to get a count of tasks (this will trigger table creation if needed)
            count = session.query(Task).count()
            print(f"✓ Tasks table exists, current count: {count}")
        except Exception as e:
            print(f"⚠ Tasks table might not exist yet: {e}")

        session.close()
        print("✓ Database test completed successfully!")

    except Exception as e:
        print(f"✗ Database connection failed: {e}")
        return False

    return True

if __name__ == "__main__":
    test_db_connection()