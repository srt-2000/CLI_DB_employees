"""
SQLAlchemy models for employee database tables.

This module defines the Employee model and related enums for database schema.
"""

from datetime import date
from enum import Enum

from sqlalchemy import String, Enum as SQLEnum, Date
from sqlalchemy.orm import mapped_column, Mapped

from app.database import Base


class Male(str, Enum):
    """
    Gender enumeration for employees.

    Enum values: male, female
    """

    male = "male"
    female = "female"


class Employee(Base):
    """
    Employee database model.

    Represents an employee record with full name (last, first, fathers),
    birth date, and gender. Table name: 'employees'.

    Attributes:
        id: Primary key (auto-incrementing integer)
        last_name: Employee's last name (max 255 characters)
        first_name: Employee's first name (max 255 characters)
        fathers_name: Employee's patronymic/middle name (max 255 characters)
        birth_date: Date of birth (date object)
        male: Gender (Male enum: male or female)
    """

    __tablename__ = "employees"

    id: Mapped[int] = mapped_column(primary_key=True)
    last_name: Mapped[str] = mapped_column(String(255), nullable=False)
    first_name: Mapped[str] = mapped_column(String(255), nullable=False)
    fathers_name: Mapped[str] = mapped_column(String(255), nullable=False)
    birth_date: Mapped[date] = mapped_column(Date, nullable=False)
    male: Mapped[Male] = mapped_column(SQLEnum(Male), nullable=False)

    def __str__(self) -> str:
        """
        String representation of Employee instance.

        Returns:
            Formatted string with employee ID and full name
        """
        return (
            f"{self.__class__.__name__}(id={self.id}, "
            f"last_name={self.last_name!r}, "
            f"first_name={self.first_name!r}, "
            f"fathers_name={self.fathers_name!r}, "
            f"birth_date={self.birth_date!r}, "
            f"male={self.male.value!r})"
        )

    def __repr__(self) -> str:
        """
        Official string representation of Employee instance.

        Returns:
            Same as __str__ for consistency
        """
        return str(self)
