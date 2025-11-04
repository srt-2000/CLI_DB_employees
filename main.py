"""
Main entry point for CLI application.

This module provides command-line interface for employee database operations
using Click framework. Each command corresponds to a specific task from the assignment.
"""

import asyncio
from pathlib import Path

import click

from app.data.test_data_generator import GeneratorTestData
from app.employees.dao import EmployeeDAO
from app.employees.workers import EmployeeDBWorker, EmployeeSelectWorker


@click.group()
def app_commands():
    """Main command group for employee database CLI application."""
    pass


@click.command(help="creating employee table")
def create_employees_table() -> None:
    """
    Create employees table in database.

    Command corresponds to task 1: creating employee table with fields
    for full name, birth date, and gender.
    """
    employees = EmployeeDAO()

    try:
        asyncio.run(employees.create_table())
        print("Table Employees created successfully")
    except Exception as e:
        print(f"Error during table creation: {e}")


@click.command(
    help="create new employee, example - 'Ivanov Petr Sergeevich' 2000-07-12 Male"
)
@click.option(
    "--new_employee_raw_data",
    type=str,
    prompt="Input a new employee data, format: FIO, birth date, male",
    help="You have to input a new employee data",
)
def create_employee(new_employee_raw_data) -> None:
    """
    Create a new employee record in database.

    Command corresponds to task 2: creating employee record with user input.
    Creates Employee object and saves it to database.

    Args:
        new_employee_raw_data: Raw string with employee data in format:
            "LastName FirstName FathersName YYYY-MM-DD Gender"
    """
    try:
        asyncio.run(EmployeeDBWorker.create_employee(new_employee_raw_data))
    except Exception as e:
        print(f"Error {e}")


@click.command(help="get all employees with age and sorted")
def get_employees() -> None:
    """
    Display all unique employees sorted by full name with calculated age.

    Command corresponds to task 3: displays all employees with unique FIO+date,
    sorted by FIO, showing full name, birth date, gender, and age in years.
    """
    try:
        asyncio.run(EmployeeSelectWorker.get_employees_with_age())
    except Exception as e:
        print(f"Error: {e}")


@click.command(help="get employees with male gender and last name starting with 'F'")
def get_male_f_employees() -> None:
    """
    Query and display male employees with last name starting with 'F'.

    Command corresponds to task 5: queries database for employees matching
    criteria (male gender, last name starts with 'F') and measures execution time.
    """
    try:
        asyncio.run(EmployeeSelectWorker.get_male_f_employees())
    except Exception as e:
        print(f"Error: {e}")


@click.command(help="generate employees from JSON and insert into DB")
def generate_and_insert_employees() -> None:
    """
    Generate test employees data and insert into database.

    Command corresponds to task 4: generates 1,000,000 unique employees
    and 100 male employees with last names starting with 'F', saves to JSON file,
    then bulk inserts into database using batch processing.
    """
    # Data JSON file path
    json_path = Path("app/data/test_data_employees_db.JSON")

    # Optimal batch size for performance (balances memory usage and speed)
    batch_size = 1000

    # Initialize generator
    data_generator = GeneratorTestData()

    try:
        # Generate data and save directly to JSON file (streaming to avoid memory overflow)
        data_generator.generate_million_employees(json_path)
        data_generator.generate_hundred_male_f_employees(json_path)

        # Insert into database (method reads from JSON file in batches)
        asyncio.run(EmployeeDBWorker.insert_test_employees_data(batch_size, json_path))

    except Exception as e:
        print(f"Error: {e}")


@click.command(help="create create_idx_male_last_name index")
def create_idx_male_last_name() -> None:
    """
    Create database indexes for query optimization.

    Command corresponds to task 6: creates composite index on (last_name, male)
    with text_pattern_ops for optimizing LIKE 'F%' queries and updates table statistics.
    """
    employees = EmployeeDAO()

    try:
        asyncio.run(employees.create_indexes())
        print("Index create_idx_male_last_name created")
    except Exception as e:
        print(f"Error creating index: {e}")


@click.command(help="drop")
def drop_employees_table():
    """
    Drop employees table from database.

    Utility command for removing the employees table and all its data.
    Use with caution as this action cannot be undone.
    """
    employees = EmployeeDAO()

    try:
        asyncio.run(employees.drop_table())
        print("Table Employees dropped")
    except Exception as e:
        print(f"Error during table dropping: {e}")


app_commands.add_command(create_employees_table, name="1")
app_commands.add_command(create_employee, name="2")
app_commands.add_command(get_employees, name="3")
app_commands.add_command(generate_and_insert_employees, name="4")
app_commands.add_command(get_male_f_employees, name="5")
app_commands.add_command(create_idx_male_last_name, name="6")
app_commands.add_command(drop_employees_table, name="7")


if __name__ == "__main__":
    app_commands()
