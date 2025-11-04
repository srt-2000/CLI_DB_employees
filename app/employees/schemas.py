"""
Pydantic schemas for employee data validation.

This module provides Pydantic models for validating employee data
before database operations, including age validation rules.
"""

from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, field_validator


class EmployeeInDB(BaseModel):
    """
    Pydantic schema for employee data validation.

    Validates employee data including age constraints (18-65 years).
    Used for input validation before creating Employee database records.

    Attributes:
        first_name: Employee's first name (string)
        fathers_name: Employee's patronymic/middle name (string)
        last_name: Employee's last name (string)
        birth_date: Date of birth (date object, validated for age 18-65)
        male: Gender, must be "male" or "female" (literal string)

    Raises:
        ValueError: If birth_date doesn't meet age requirements
    """

    first_name: str
    fathers_name: str
    last_name: str
    birth_date: date
    male: Literal["male", "female"]

    model_config = ConfigDict(from_attributes=True)

    @field_validator("birth_date")
    @classmethod
    def validate_age(cls, v: date) -> date:
        """
        Validate that employee age is between 18 and 65 years.

        Checks that birth_date results in age within acceptable range:
        - At least 18 years old (born at least 18 years before today)
        - No older than 65 years (born no more than 65 years before today)
        - Cannot be a future date

        Args:
            v: Birth date to validate

        Returns:
            Validated birth date

        Raises:
            ValueError: If age is outside 18-65 range or date is in future
        """
        today = date.today()

        # Calculate date boundaries for age validation
        min_date = today.replace(year=today.year - 18)  # Must be at least 18
        max_date = today.replace(year=today.year - 65)  # Must be no older than 65

        # Validate date is not in future
        if v > today:
            raise ValueError("Employee hasn't born yet")
        # Validate minimum age (18 years)
        if v > min_date:
            raise ValueError("Employee must be at least 18 years old")
        # Validate maximum age (65 years)
        if v < max_date:
            raise ValueError("Employee must be no older than 65 years")

        return v
