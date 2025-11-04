"""
Database configuration and base model.

This module provides database connection setup, session management,
and the base model class for all SQLAlchemy models.
"""

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncAttrs
from sqlalchemy.orm import DeclarativeBase

from app.config import get_db_url


DATABASE_URL = get_db_url()
async_engine = create_async_engine(DATABASE_URL)
async_session_maker = async_sessionmaker(async_engine)
# Note: expire_on_commit=False could improve performance by allowing access to objects
# from memory without additional DB queries, but may cause stale data issues


class Base(AsyncAttrs, DeclarativeBase):
    """Base model class for all SQLAlchemy models."""

    __abstract__ = True
