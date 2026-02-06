from fastapi import Depends
from sqlalchemy.orm import Session
from app.database.session import get_db


def get_database() -> Session:
    """Dependency to get database session"""
    return Depends(get_db)