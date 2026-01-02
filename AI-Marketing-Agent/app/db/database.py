# Placeholder for database connection
# For demo purposes, the agent works without database

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# This will be configured when database is needed
engine = None
SessionLocal = None


def get_db():
    """Placeholder for database session."""
    pass
