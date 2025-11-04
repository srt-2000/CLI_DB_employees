"""
Base Data Access Object (DAO) for database operations.

This module provides a base class for all DAOs with common CRUD operations
using SQLAlchemy async sessions.
"""

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.future import select
from app.database import async_session_maker, async_engine


class BaseDAO:
    """Base Data Access Object with common CRUD operations."""

    model = None

    @classmethod
    async def create_table(cls):
        """
        Create table for the model in database.

        Uses SQLAlchemy metadata to create all tables defined by the model.
        """
        async with async_engine.begin() as connection:
            await connection.run_sync(cls.model.metadata.create_all)

    @classmethod
    async def drop_table(cls):
        """
        Drop table for the model from database.

        Removes all tables defined by the model metadata.
        Warning: This will delete all data in the table.
        """
        async with async_engine.begin() as connection:
            await connection.run_sync(cls.model.metadata.drop_all)

    @classmethod
    async def find_all(cls, **filter_by):
        """
        Find all records matching filter criteria.

        Args:
            **filter_by: Keyword arguments for filtering (e.g., male=Male.male)

        Returns:
            List of model instances matching the criteria
        """
        async with async_session_maker() as session:
            query = select(cls.model).filter_by(**filter_by)
            result = await session.execute(query)
            return result.scalars().all()

    @classmethod
    async def add(cls, **values):
        """
        Add a new record to database.

        Args:
            **values: Keyword arguments matching model fields

        Returns:
            Created model instance

        Raises:
            SQLAlchemyError: If database operation fails
        """
        async with async_session_maker() as session:
            async with session.begin():
                new_instance = cls.model(**values)
                session.add(new_instance)
                try:
                    await session.commit()
                except SQLAlchemyError as e:
                    await session.rollback()
                    raise e
                return new_instance
