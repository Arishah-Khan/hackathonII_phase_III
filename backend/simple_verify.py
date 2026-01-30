"""
Simple script to verify that the database tables were created correctly.
"""
from sqlmodel import SQLModel, create_engine, inspect
from sqlalchemy import text
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Get database URL from environment
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./todo.db")

# Create the engine
engine = create_engine(DATABASE_URL, echo=False)

def verify_tables():
    """
    Verify that the tasks table exists in the database.
    """
    print("Verifying database tables...")

    # Get table names from the database
    insp = inspect(engine)
    table_names = insp.get_table_names()

    print(f"Tables in database: {table_names}")

    # Check if 'task' table exists (the table name is based on the model name)
    if 'task' in [table.lower() for table in table_names]:
        print("SUCCESS: Tasks table exists!")

        # Get column information
        columns = insp.get_columns('task')
        print("Tasks table columns:")
        for col in columns:
            print(f"  - {col['name']} ({col['type']})")
    else:
        print("ERROR: Tasks table does not exist!")
        return False

    print("SUCCESS: Database verification completed successfully!")
    return True

if __name__ == "__main__":
    verify_tables()