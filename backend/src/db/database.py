from sqlmodel import create_engine, Session
from sqlalchemy import text
from dotenv import load_dotenv
import os
from typing import Generator
from contextlib import contextmanager

# Load environment variables
load_dotenv()

# Get database URL from environment
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./todo.db")

# Create the engine with connection pool settings for cloud databases (Neon)
# pool_pre_ping: Test connections before use to detect stale/dropped SSL connections
# pool_recycle: Recycle connections after 300 seconds to prevent SSL timeouts
# pool_size: Number of connections to keep in the pool
# max_overflow: Allow up to 10 additional connections under load
engine = create_engine(
    DATABASE_URL,
    echo=False,
    pool_pre_ping=True,
    pool_recycle=300,
    pool_size=5,
    max_overflow=10,
)

def get_session() -> Generator[Session, None, None]:
    """
    Get a database session.
    """
    with Session(engine) as session:
        yield session

@contextmanager
def get_db_session():
    """
    Context manager for database sessions.
    """
    session = Session(engine)
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()

def create_db_and_tables():
    """
    Create database tables on application startup.
    """
    # Import all models here to ensure they're registered with SQLModel metadata
    from src.models.task import Task
    from src.models.conversation import Conversation
    from src.models.message import Message
    from sqlmodel import SQLModel

    print("Creating database tables...")
    SQLModel.metadata.create_all(engine)
    print("Database tables created successfully!")

    # Run migrations for missing columns
    _run_migrations()


def _run_migrations():
    """
    Run database migrations to add missing columns.
    SQLModel's create_all doesn't add new columns to existing tables.
    """
    migrations = [
        # Add user_id column to message table if it doesn't exist
        """
        DO $$
        BEGIN
            IF NOT EXISTS (
                SELECT 1 FROM information_schema.columns
                WHERE table_name = 'message' AND column_name = 'user_id'
            ) THEN
                ALTER TABLE message ADD COLUMN user_id VARCHAR NOT NULL DEFAULT '';
                CREATE INDEX IF NOT EXISTS ix_message_user_id ON message(user_id);
            END IF;
        END $$;
        """,
    ]

    with engine.connect() as connection:
        for migration in migrations:
            try:
                connection.execute(text(migration))
                connection.commit()
                print("Migration applied successfully")
            except Exception as e:
                print(f"Migration warning (may be expected): {e}")
                connection.rollback()