"""
Database initialization script for the Todo Application Backend.
This script can be run manually to create database tables.
"""
from src.db.database import create_db_and_tables

def init_database():
    """
    Initialize the database by creating all required tables.
    """
    print("Initializing database...")
    create_db_and_tables()
    print("Database tables created successfully!")

if __name__ == "__main__":
    init_database()