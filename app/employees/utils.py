"""
Utility functions for employee data processing.

This module provides utility classes for serialization, calculations,
formatting, and I/O operations related to employee data.
"""

import time
from datetime import datetime, date
from pathlib import Path
from typing import Iterator, Any, Callable, Awaitable

import ijson
from tabulate import tabulate

from app.employees.models import Employee


class SerializeUtils:
    """
    Utility class for data serialization and conversion operations.

    Handles parsing raw input, JSON file operations, and object-to-dictionary conversion.
    """
    @staticmethod
    def raw_data_to_dict(new_employee_raw_data: str) -> dict[str, str | date]:
        """
        Parse raw string input into structured employee dictionary.

        Parses input string in format: "LastName FirstName FathersName YYYY-MM-DD Gender"
        and converts to dictionary with proper types (date object, lowercase gender).

        Args:
            new_employee_raw_data: Raw string with employee data

        Returns:
            Dictionary with employee fields: last_name, first_name, fathers_name,
            birth_date (date object), male (lowercase string)

        Raises:
            ValueError: If date format is incorrect or insufficient fields provided
        """
        # Remove quotes if present in input
        clear_data = new_employee_raw_data.replace('"', "").replace("'", "")
        employee_create = clear_data.split()
        new_employee_data = {
            "last_name": employee_create[0],
            "first_name": employee_create[1],
            "fathers_name": employee_create[2],
            "birth_date": datetime.strptime(employee_create[3], "%Y-%m-%d").date(),
            "male": employee_create[4].lower(),
        }

        return new_employee_data

    @staticmethod
    def batch_read_json_file(json_path: Path, batch_size: int) -> Iterator[list[dict]]:
        """
        Read JSON file and yield batches of dictionaries for memory-efficient processing.

        Uses streaming JSON parser (ijson) to read large JSON files without loading
        entire content into memory. Yields batches of specified size for processing.

        Args:
            json_path: Path to JSON file containing array of employee objects
            batch_size: Number of records to include in each batch

        Yields:
            List of dictionaries with employee data (each batch contains batch_size items)

        Note:
            File must contain JSON array with items at root level.
            Uses binary mode for efficient streaming with ijson.
        """
        batch_data = []

        # Stream JSON file in binary mode - read items one by one without loading entire file
        # This prevents memory overflow with large files (e.g., 1M+ records)
        with open(json_path, "rb") as f:
            parser = ijson.items(f, "item")

            for employee in parser:
                batch_data.append(employee)

                # When batch reaches target size, yield it and start new batch
                if len(batch_data) >= batch_size:
                    yield batch_data
                    # Create new list instead of clearing to avoid reference issues
                    batch_data = []

        # Yield remaining items if batch is not empty (final partial batch)
        if batch_data:
            yield batch_data

    @staticmethod
    def convert_employees_to_dict(employees: list[Employee]) -> list[dict]:
        """
        Convert SQLAlchemy Employee objects to list of dictionaries for display.

        Extracts relevant fields from Employee objects and formats them
        into dictionaries suitable for table display.

        Args:
            employees: List of Employee SQLAlchemy model instances

        Returns:
            List of dictionaries with keys: FIO, Date of birth, Gender
        """
        employees_data = []
        for employee in employees:
            # Construct full name (Last First Fathers)
            full_name = (
                f"{employee.last_name} {employee.first_name} {employee.fathers_name}"
            )
            employees_data.append(
                {
                    "FIO": full_name,
                    "Date of birth": str(employee.birth_date),
                    "Gender": employee.male.value,
                }
            )
        return employees_data


class CalculateUtils:
    """
    Utility class for age and time calculations.

    Provides methods for calculating employee age and measuring execution time.
    """

    @staticmethod
    def calculate_age(birth_date: date) -> int:
        """
        Calculate full years age from birthdate.

        Calculates age in complete years, accounting for whether birthday
        has occurred this year. Returns 0 or positive integer.

        Args:
            birth_date: Date of birth

        Returns:
            Number of full years (integer >= 0)

        Example:
            If today is 2024-03-15 and birth_date is 2000-03-20,
            returns 23 (birthday hasn't occurred yet this year)
        """
        today = date.today()
        age = today.year - birth_date.year
        # Subtract 1 if birthday hasn't occurred this year
        if (today.month, today.day) < (birth_date.month, birth_date.day):
            age -= 1
        return age

    @staticmethod
    async def measure_execution_time(
        async_func: Callable[[], Awaitable[Any]],
    ) -> tuple[Any, float]:
        """
        Measure execution time of async function with high precision.

        Uses time.perf_counter() for monotonic, high-resolution timing
        suitable for measuring performance of database queries and operations.

        Args:
            async_func: Async callable (function/coroutine) to measure.
                Must be a callable that returns an awaitable.

        Returns:
            Tuple containing:
                - Function result (any type)
                - Execution time in seconds (float, high precision)

        Example:
            result, time = await measure_execution_time(lambda: db_query())
        """
        start_time = time.perf_counter()
        result = await async_func()
        end_time = time.perf_counter()
        execution_time = end_time - start_time
        return result, execution_time


class FormatUtils:
    """
    Utility class for formatting and displaying employee data.

    Provides methods for formatting data into human-readable table format.
    """

    @staticmethod
    def format_table_output(employees_data: list[dict]) -> None:
        """
        Format and print employees data in formatted table.

        Uses tabulate library to create a grid-formatted table from
        list of dictionaries. Dictionary keys become column headers.

        Args:
            employees_data: List of dictionaries with employee data.
                Each dictionary should have consistent keys (e.g., FIO, Date of birth, Gender)

        Note:
            If list is empty, prints "No employees found" message.
        """
        if not employees_data:
            print("No employees found")
            return

        # Use 'keys' as headers and 'grid' format for clean table display
        print(tabulate(employees_data, headers="keys", tablefmt="grid"))
