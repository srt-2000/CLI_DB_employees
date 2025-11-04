"""
Business logic layer for employee database operations.

This module contains service classes that handle business logic
for employee operations, separating concerns from data access layer.
"""

from datetime import datetime, date
from pathlib import Path

from pydantic import ValidationError

from app.employees.dao import EmployeeDAO
from app.employees.models import Male
from app.employees.schemas import EmployeeInDB
from app.employees.utils import SerializeUtils, CalculateUtils, FormatUtils


class EmployeeDBWorker:
    """
    Service class for employee database write operations.

    Handles creation and bulk insertion of employees with validation.
    """
    @staticmethod
    async def create_employee(new_employee_raw_data: str) -> None:
        """
        Create a new employee record from raw input data.

        Parses raw string input, validates data through Pydantic schema,
        and saves to database. Handles validation and format errors gracefully.

        Args:
            new_employee_raw_data: Raw string with employee data in format:
                "LastName FirstName FathersName YYYY-MM-DD Gender"

        Raises:
            ValidationError: If data doesn't pass Pydantic validation
            ValueError: If date format is incorrect
        """
        new_employee_data: dict[str, str | date] = SerializeUtils.raw_data_to_dict(
            new_employee_raw_data
        )

        try:
            # Validate data against schema (age, format, etc.)
            EmployeeInDB.model_validate(new_employee_data)
            await EmployeeDAO.add(**new_employee_data)
            print(f"Employee {new_employee_data['last_name']} created")

        except ValidationError as e:
            print(f"Validation error: {e}")

        except ValueError as e:
            print(f"Data format error: {e}")

        except Exception as e:
            print(f"Unexpected error: {e}")

    @staticmethod
    async def insert_test_employees_data(batch_size: int, json_path: Path) -> None:
        """
        Bulk insert employees from JSON file using batch processing.

        Reads employee data from JSON file in batches to avoid memory overflow,
        converts date strings to date objects, and inserts into database.
        Uses streaming JSON parser for efficient memory usage.

        Args:
            batch_size: Number of records to process in each batch
            json_path: Path to JSON file containing employee data

        Raises:
            Exception: If insertion fails or file cannot be read
        """
        try:
            print(f"Starting insertion of employees from {json_path}...")
            inserted = 0
            batch_num = 0

            # Process all batches from generator (streaming to avoid memory issues)
            for batch_data in SerializeUtils.batch_read_json_file(
                json_path, batch_size
            ):
                batch_num += 1

                # Convert date strings from JSON back to date objects for database
                # JSON stores dates as ISO strings, but database needs date objects
                for employee in batch_data:
                    if isinstance(employee.get("birth_date"), str):
                        employee["birth_date"] = datetime.strptime(
                            employee["birth_date"], "%Y-%m-%d"
                        ).date()

                # Insert batch into database using bulk operation
                await EmployeeDAO.bulk_add(batch_data)
                inserted += len(batch_data)
                print(f"Inserted: {inserted} employees")

                # Explicitly clear batch from memory to help garbage collection
                del batch_data

            print(f"Successfully inserted {inserted} employees")

        except Exception as e:
            print(f"Error during bulk insertion: {e}")
            raise


class EmployeeSelectWorker:
    """
    Service class for employee database read operations.

    Handles queries and data retrieval with formatting and calculations.
    """

    @staticmethod
    async def get_employees_with_age() -> None:
        """
        Get all unique employees sorted by full name with calculated age.

        Retrieves all employees, filters for uniqueness by (FIO, birth_date) combination,
        calculates age in full years, sorts by full name (last, first, fathers),
        and displays in formatted table.

        Task 3: Display all unique employees (FIO+date) sorted by FIO with age.
        """
        try:
            all_employees = await EmployeeDAO.find_all()
            # Use dictionary with tuple key for uniqueness by (FIO, birth_date)
            # This ensures only one record per unique combination
            unique_data: dict[tuple[str, date], dict] = {}

            for employee in all_employees:
                fio = f"{employee.last_name} {employee.first_name} {employee.fathers_name}"
                key = (fio, employee.birth_date)

                # Only add if unique (FIO+date combination)
                # If same person appears multiple times, only first occurrence is kept
                if key not in unique_data:
                    unique_data[key] = {
                        "FIO": fio,
                        "Date of birth": str(employee.birth_date),
                        "Gender": employee.male.value,
                        "Age": CalculateUtils.calculate_age(employee.birth_date),
                    }

            # Convert dictionary values to list and sort by FIO
            # Sorting ensures consistent output order
            select_data = sorted(unique_data.values(), key=lambda x: x["FIO"])
            FormatUtils.format_table_output(select_data)

        except Exception as e:
            print(f"Error during getting employees with age: {e}")

    @staticmethod
    async def get_male_f_employees() -> None:
        """
        Query male employees with last name starting with 'F' and measure execution time.

        Performs database query with filters (male=Male.male, last_name LIKE 'F%'),
        measures query execution time, and displays results in formatted table.

        Task 5: Query with criteria and measure execution time for performance analysis.
        """
        try:
            # Define async function wrapper for time measurement
            # This allows measuring only the database query execution time
            async def execute_query():
                return await EmployeeDAO.find_by_male_f_filters(
                    male=Male.male, last_name_like="F%"
                )

            # Execute query with precise time measurement using perf_counter
            employees, execution_time = await CalculateUtils.measure_execution_time(
                execute_query
            )

            # Convert SQLAlchemy Employee objects to dictionaries for display
            employees_data = SerializeUtils.convert_employees_to_dict(employees)

            # Display results in formatted table
            FormatUtils.format_table_output(employees_data)

            # Display execution time in both seconds and milliseconds
            print(
                f"\nExecution time: {execution_time:.3f}s ({execution_time * 1000:.2f}ms)"
            )

        except Exception as e:
            print(f"Error during getting employees: {e}")
