"""
Data Access Object for Employee model.

This module provides database operations specific to Employee model,
including bulk operations and custom filtering methods.
"""

from sqlalchemy import insert, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.future import select

from app.dao.base_dao import BaseDAO
from app.database import async_engine, async_session_maker
from app.employees.models import Employee


class EmployeeDAO(BaseDAO):
    """
    Data Access Object for Employee model operations.

    Extends BaseDAO with Employee-specific methods for bulk operations,
    custom filtering, and database optimization.
    """

    model = Employee

    @classmethod
    async def create_table(cls):
        """
        Create employees table in database.

        Creates table structure defined by Employee model.
        """
        async with async_engine.begin() as connection:
            await connection.run_sync(cls.model.metadata.create_all)

    @classmethod
    async def drop_table(cls):
        """
        Drop employees table from database.

        Removes employees table and all its data.
        """
        async with async_engine.begin() as connection:
            await connection.run_sync(cls.model.metadata.drop_all)

    @classmethod
    async def bulk_add(cls, batch_data: list[dict]) -> None:
        """
        Bulk insert employees into database with batching.

        Args:
            batch_data: List of dictionaries with batched employee data
        """
        async with async_session_maker() as session:
            try:
                stmt = insert(cls.model).values(batch_data)
                await session.execute(stmt)
                await session.commit()

            except SQLAlchemyError as e:
                await session.rollback()
                raise e

    @classmethod
    async def find_by_male_f_filters(cls, **filters) -> list[Employee]:
        """
        Find employees with filters including LIKE operator support.

        Supports both equality filters and LIKE pattern matching for last_name.
        Used for queries like: male=Male.male AND last_name LIKE 'F%'

        Args:
            **filters: Filter conditions. Special key 'last_name_like' enables
                LIKE pattern matching (e.g., last_name_like='F%').
                Other keys use equality matching (e.g., male=Male.male).

        Returns:
            List of Employee objects matching the filter criteria
        """
        async with async_session_maker() as session:
            query = select(cls.model)

            # Apply filters dynamically
            for key, value in filters.items():
                if key == "last_name_like":
                    # Use LIKE operator for pattern matching on last_name
                    # This enables prefix searches like 'F%' for last names starting with F
                    query = query.filter(cls.model.last_name.like(value))
                else:
                    # Use equality filter for other fields
                    query = query.filter(getattr(cls.model, key) == value)

            result = await session.execute(query)
            return result.scalars().all()

    @classmethod
    async def create_indexes(cls):
        """
        Create database indexes for query performance optimization.

        Creates composite index on (last_name text_pattern_ops, male) which
        optimizes LIKE 'F%' prefix queries on last_name column when combined
        with male filter. The text_pattern_ops operator class is specifically
        designed for prefix pattern matching.

        Also runs ANALYZE to update PostgreSQL query planner statistics,
        ensuring the new index is considered for query planning.
        """
        async with async_engine.begin() as connection:
            # Create composite index with text_pattern_ops for LIKE prefix queries
            # text_pattern_ops enables efficient prefix matching for 'F%' patterns
            await connection.execute(
                text(
                    "CREATE INDEX IF NOT EXISTS idx_f_last_name_pattern_male ON employees(last_name text_pattern_ops, male)"
                )
            )

            # Update table statistics for query planner
            # This ensures PostgreSQL considers the new index in query plans
            await connection.execute(text("ANALYZE employees"))
