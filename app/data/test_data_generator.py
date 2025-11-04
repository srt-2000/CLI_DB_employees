"""
Test data generator for employee database.

This module provides functionality to generate large volumes of test employee data
using Faker library, with validation and direct file writing for memory efficiency.
"""

import json
from datetime import date
from pathlib import Path

from faker import Faker

from app.employees.models import Male
from app.employees.schemas import EmployeeInDB


class GeneratorTestData:
    """
    Generator for test employee data using Faker library.

    Generates valid employee data with proper validation and writes directly
    to JSON files in batches to avoid memory overflow with large datasets.
    """

    def __init__(self, locale: str = "en_US"):
        """
        Initialize generator with Faker instance.

        Args:
            locale: Locale for Faker (default: "en_US")
        """
        self.faker = Faker(locale)

    def generate_million_employees(self, filepath: str | Path) -> None:
        """
        Generate 1,000,000 unique employees and save directly to JSON file.

        Generates unique employee records with equal gender distribution,
        validates each record through Pydantic schema, and writes to JSON
        file in batches to avoid memory overflow. Uses streaming write
        approach for large datasets.

        Args:
            filepath: Path to JSON file for saving employee data.
                Parent directory will be created if it doesn't exist.

        Note:
            - Uses set for uniqueness check (FIO + birth_date)
            - Validates all records through EmployeeInDB schema
            - Writes in batches of 1000 records for efficiency
            - Progress printed every 10,000 iterations
        """
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)

        # Use set to track unique combinations (last_name, first_name, fathers_name, birth_date)
        unique_set: set[tuple[str, str, str, date]] = set()
        today = date.today()
        # Calculate date boundaries for age validation (18-65 years)
        min_date = today.replace(year=today.year - 65)
        max_date = today.replace(year=today.year - 18)

        batch_size = 1000  # Write to file in batches to balance memory and I/O
        batch: list[dict[str, str | date]] = []
        generated_count = 0
        iteration = 0

        print("Generating 1,000,000 employees...")

        with open(filepath, "w", encoding="utf-8") as f:
            f.write("[\n")
            first_item = True

            while generated_count < 1000000:
                iteration += 1
                # Print progress every 10,000 iterations
                if iteration % 10000 == 0:
                    print(f"Progress: {generated_count}/1,000,000")

                # Generate random employee data using Faker
                last_name = self.faker.last_name()
                first_name = self.faker.first_name()
                fathers_name = self.faker.first_name()
                birth_date = self.faker.date_between(
                    start_date=min_date, end_date=max_date
                )

                # Equal distribution of gender (alternating male/female)
                male = Male.male if generated_count % 2 == 0 else Male.female

                # Check uniqueness by (last_name, first_name, fathers_name, birth_date)
                key = (last_name, first_name, fathers_name, birth_date)
                if key in unique_set:
                    continue

                unique_set.add(key)

                # Prepare data dictionary for validation and JSON
                employee_data = {
                    "last_name": last_name,
                    "first_name": first_name,
                    "fathers_name": fathers_name,
                    "birth_date": birth_date.isoformat(),  # ISO format for JSON
                    "male": male.value,
                }

                # Validate through Pydantic schema before saving
                try:
                    validation_data = employee_data.copy()
                    validation_data["birth_date"] = birth_date  # Convert back to date for validation
                    EmployeeInDB.model_validate(validation_data)
                    batch.append(employee_data)

                    # Write batch to file when it reaches target size
                    if len(batch) >= batch_size:
                        for emp in batch:
                            if not first_item:
                                f.write(",\n")
                            f.write("  ")
                            json.dump(emp, f, ensure_ascii=False)
                            first_item = False
                        batch.clear()
                        f.flush()  # Ensure data is written to disk

                    generated_count += 1
                except Exception:
                    # Skip invalid records (should not happen with Faker, but safety check)
                    continue

            # Write remaining batch (partial batch at end)
            for emp in batch:
                if not first_item:
                    f.write(",\n")
                f.write("  ")
                json.dump(emp, f, ensure_ascii=False)
                first_item = False

            f.write("\n]")

        print(f"Generated and saved {generated_count} unique employees to {filepath}")

    def generate_hundred_male_f_employees(self, filepath: str | Path) -> None:
        """
        Generate 100 male employees with last name starting with 'F' and append to JSON file.

        Generates employees matching specific criteria (male gender, last name starts with 'F'),
        validates through Pydantic schema, and appends to existing JSON array file.
        Handles JSON array structure by removing closing bracket, appending, and re-closing.

        Args:
            filepath: Path to existing JSON file containing employee array.
                File must already exist and contain valid JSON array.

        Note:
            - Only generates employees with last names starting with 'F' (case-insensitive)
            - All employees have male gender
            - Validates each record before appending
            - Modifies existing file by appending to JSON array
        """
        filepath = Path(filepath)
        today = date.today()
        # Calculate date boundaries for age validation (18-65 years)
        min_date = today.replace(year=today.year - 65)
        max_date = today.replace(year=today.year - 18)

        print("Generating 100 employees (male, last name starts with 'F')...")

        generated_count = 0

        # Open existing file in read+write mode to append to JSON array
        with open(filepath, "r+", encoding="utf-8") as f:
            # Move to end of file to find closing bracket
            f.seek(0, 2)  # Seek to end of file
            file_size = f.tell()

            # Find last ']' bracket and remove it to allow appending
            f.seek(max(0, file_size - 10))  # Read last 10 characters
            tail = f.read()
            pos = tail.rfind("]")
            if pos != -1:
                f.seek(file_size - len(tail) + pos)
                f.truncate()  # Remove closing bracket

            # Add comma separator if file is not empty (more than just opening bracket)
            f.seek(0, 2)
            current_pos = f.tell()
            if current_pos > 2:  # More than just '[\n'
                f.write(",\n")

            # Generate and append employees matching criteria
            while generated_count < 100:
                # Generate last name starting with 'F' (case-insensitive)
                # Loop until we get a name starting with 'F'
                last_name = self.faker.last_name()
                while last_name[0].upper() != "F":
                    last_name = self.faker.last_name()

                # Generate other employee data
                first_name = self.faker.first_name()
                fathers_name = self.faker.first_name()
                birth_date = self.faker.date_between(
                    start_date=min_date, end_date=max_date
                )

                # Prepare data for validation (with date object for Pydantic)
                validation_data = {
                    "last_name": last_name,
                    "first_name": first_name,
                    "fathers_name": fathers_name,
                    "birth_date": birth_date,
                    "male": Male.male.value,
                }

                # Validate through Pydantic schema
                try:
                    EmployeeInDB.model_validate(validation_data)

                    # Prepare data for JSON (date as ISO string)
                    employee_data = {
                        "last_name": last_name,
                        "first_name": first_name,
                        "fathers_name": fathers_name,
                        "birth_date": birth_date.isoformat(),
                        "male": Male.male.value,
                    }

                    # Write employee record to file
                    f.write("  ")
                    json.dump(employee_data, f, ensure_ascii=False)
                    generated_count += 1

                    # Add comma separator except for last item
                    if generated_count < 100:
                        f.write(",\n")
                    else:
                        f.write("\n")

                    f.flush()  # Ensure data is written
                except Exception:
                    # Skip invalid records (should not happen, but safety check)
                    continue

            # Close JSON array with closing bracket
            f.write("]")

        print(f"Generated and appended {generated_count} employees to {filepath}")


# Example usage (commented out):
# test_data = GeneratorTestData()
# test_data.generate_million_employees("test_data_employees_db.JSON")
# test_data.generate_hundred_male_f_employees("test_data_employees_db.JSON")
