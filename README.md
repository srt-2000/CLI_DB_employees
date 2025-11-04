# CLI DB Employees

A command-line application for managing employee database operations with PostgreSQL. This application implements a complete employee management system with data generation, bulk insertion, querying, and performance optimization capabilities.

## Overview

This application provides a CLI interface for employee database operations, implementing all requirements from the assignment. It supports creating employee records, generating large test datasets, querying with filters, and database optimization.

### Key Features

- **Employee Management**: Create and manage employee records with full name, birth date, and gender
- **Bulk Operations**: Generate and insert 1,000,000+ employee records efficiently
- **Data Validation**: Pydantic-based validation ensuring data integrity
- **Performance Optimization**: Database indexing for query optimization
- **Memory-Efficient Processing**: Streaming JSON parsing and batch processing for large datasets

## Technical Stack

- **Python**: 3.12+
- **Database**: PostgreSQL 17 (via Docker)
- **ORM**: SQLAlchemy 2.0.44 (async)
- **Database Driver**: asyncpg 0.30.0
- **CLI Framework**: Click 8.3.0
- **Data Validation**: Pydantic 2.12.3
- **Configuration**: Pydantic Settings 2.11.0
- **Data Generation**: Faker 37.12.0
- **JSON Streaming**: ijson 3.4.0
- **Table Formatting**: tabulate 0.9.0
- **Dependency Manager**: UV
- **Containerization**: Docker & Docker Compose

## Requirements

- Python >= 3.12
- Docker and Docker Compose
- UV package manager

## Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd CLI_DB_employees
   ```

2. **Install dependencies using UV**:
   ```bash
   uv sync
   ```

3. **Set up environment variables**:
   - Rename `.example_env` to `.env`:
     ```bash
     cp .example_env .env
     ```
   - The `.env` file contains all required database connection settings

4. **Start PostgreSQL database**:
   ```bash
   docker-compose up -d
   ```

5. **Verify database is running**:
   ```bash
   docker-compose ps
   ```

## Configuration

### Environment Variables

The `.env` file contains the following variables:

- `DB_HOST`: Database host (default: "postgres")
- `DB_PORT`: Database port (default: "5432")
- `DB_NAME`: Database name (default: "AAApp")
- `DB_USER`: Database user (default: "admin")
- `DB_PASSWORD`: Database password
- `DB_LOCAL_CONNECTION`: Local connection string (default: "localhost:5433")
- `SECRET_KEY`: Secret key for authentication
- `ALGORITHM`: Algorithm for authentication (default: "HS256")

**Note**: You can simply rename `.example_env` to `.env` to get started with default configuration.

## Usage

The application is run from the command line with numbered commands corresponding to tasks:

```bash
python main.py <command>
```

### Command 1: Create Employees Table

Creates the employees table in the database with fields for full name (last, first, fathers), birth date, and gender.

**Task**: Creating employee table with fields representing "Full Name", "birth date", "gender".

```bash
python main.py 1
```

**Output**: `Table Employees created successfully`

### Command 2: Create Employee Record

Creates a new employee record from user input. The command prompts for employee data or accepts it as an option.

**Task**: Creating employee record. Creates Employee object and saves to database. Object has methods to save to DB and calculate age.

```bash
python main.py 2 --new_employee_raw_data "Ivanov Petr Sergeevich 2000-07-12 Male"
```

**Format**: `"LastName FirstName FathersName YYYY-MM-DD Gender"`

**Output**: `Employee <last_name> created`

### Command 3: Display All Employees with Age

Displays all unique employees (by FIO + birth date) sorted by full name, showing FIO, birth date, gender, and age in full years.

**Task**: Display all employee records with unique FIO+date value, sorted by FIO. Show FIO, birth date, gender, and full years.

```bash
python main.py 3
```

**Output**: Formatted table with columns: FIO, Date of birth, Gender, Age

### Command 4: Generate and Insert Test Data

Generates 1,000,000 unique employees with equal gender distribution and 100 male employees with last names starting with 'F'. Saves to JSON file and bulk inserts into database using batch processing.

**Task**: Automatically fill 1,000,000 rows. Gender distribution should be relatively equal, as should initial letters of names. Add 100 rows where gender is male and last name starts with "F". Class must have a method for batch sending data to DB.

```bash
python main.py 4
```

**Process**:
1. Generates 1,000,000 unique employees and saves to `app/data/test_data_employees_db.JSON`
2. Generates 100 male employees with last names starting with 'F' and appends to JSON
3. Reads JSON file in batches (1000 records per batch)
4. Bulk inserts into database

**Output**: Progress messages showing insertion status

### Command 5: Query Male Employees with 'F' Last Name

Queries database for male employees whose last names start with 'F' and measures execution time.

**Task**: Query result from table with criteria: male gender, last name starts with "F". Measure execution time.

```bash
python main.py 5
```

**Output**:
- Formatted table with matching employees
- Execution time in seconds and milliseconds

### Command 6: Create Database Indexes

Creates composite index on (last_name, male) with `text_pattern_ops` for optimizing LIKE 'F%' prefix queries. Updates table statistics with ANALYZE.

**Task**: Optimize database or queries to speed up task 5. Ensure execution time decreases. Explain the optimization actions.

```bash
python main.py 6
```

**Output**: `Index create_idx_male_last_name created`

**Optimization Details**:
- Creates composite index `idx_f_last_name_pattern_male` on `(last_name text_pattern_ops, male)`
- `text_pattern_ops` operator class enables efficient prefix matching for LIKE queries
- Runs `ANALYZE employees` to update PostgreSQL query planner statistics

### Command 7: Drop Employees Table

Utility command to drop the employees table and all its data.

**Warning**: This action cannot be undone!

```bash
python main.py 7
```

## Project Structure

```
CLI_DB_employees/
├── app/
│   ├── config.py              # Application configuration and settings
│   ├── database.py             # Database connection and base model
│   ├── dao/
│   │   └── base_dao.py        # Base DAO with common CRUD operations
│   ├── employees/
│   │   ├── dao.py             # Employee-specific DAO operations
│   │   ├── models.py          # SQLAlchemy Employee model
│   │   ├── schemas.py         # Pydantic validation schemas
│   │   ├── workers.py         # Business logic layer (Service classes)
│   │   └── utils.py           # Utility functions (serialization, calculations, formatting)
│   └── data/
│       ├── test_data_generator.py  # Test data generation using Faker
│       └── test_data_employees_db.JSON  # Generated test data file
├── results/
│   ├── mod_5_result_1.png     # Query execution results before optimization
│   ├── mod_6_result_optim.png # Query execution results after optimization
│   └── results.md             # Detailed implementation documentation
├── tests/
│   └── __init__.py
├── docker-compose.yaml         # PostgreSQL container configuration
├── main.py                     # CLI application entry point
├── pyproject.toml              # Project dependencies and metadata
├── .example_env                # Environment variables template
└── README.md                   # This file
```

## Architecture

### Design Patterns

- **DAO (Data Access Object)**: Separation of data access logic
  - `BaseDAO`: Common CRUD operations
  - `EmployeeDAO`: Employee-specific operations (bulk insert, custom filters)

- **Service Layer**: Business logic separation
  - `EmployeeDBWorker`: Write operations (create, bulk insert)
  - `EmployeeSelectWorker`: Read operations (queries, formatting)

- **Repository Pattern**: Data access abstraction through DAOs

### Layers

1. **Models Layer** (`app/employees/models.py`):
   - SQLAlchemy models defining database schema
   - `Employee` model with fields: id, last_name, first_name, fathers_name, birth_date, male

2. **Schemas Layer** (`app/employees/schemas.py`):
   - Pydantic models for data validation
   - Age validation (18-65 years)
   - Input/output validation

3. **DAO Layer** (`app/employees/dao.py`):
   - Database operations (CRUD, bulk operations)
   - Custom query methods (filtering with LIKE)

4. **Service Layer** (`app/employees/workers.py`):
   - Business logic
   - Data processing and transformation
   - Error handling

5. **Utilities Layer** (`app/employees/utils.py`):
   - Serialization utilities
   - Age calculation
   - Table formatting
   - Execution time measurement

## Performance Optimization

### Batch Processing

- **JSON Streaming**: Uses `ijson` library for memory-efficient parsing of large JSON files
- **Batch Insertion**: Processes data in batches of 1000 records to balance memory usage and speed
- **Direct File Writing**: Test data generator writes directly to file in batches to avoid memory overflow

### Database Optimization

- **Composite Index**: `(last_name text_pattern_ops, male)` for optimizing LIKE 'F%' queries
- **Statistics Update**: `ANALYZE employees` ensures query planner uses the index
- **Async Operations**: All database operations use async/await for better performance

### Memory Management

- Streaming JSON parsing prevents loading entire files into memory
- Explicit batch clearing after processing
- Batch size optimization (1000 records per batch)

## Development

### Code Standards

- **Type Annotations**: All functions use modern type hints
- **Docstrings**: All modules, classes, and methods have comprehensive English docstrings
- **Error Handling**: Proper exception handling with informative messages
- **Async/Await**: Asynchronous operations for I/O-bound tasks

### Running the Application

```bash
# Activate virtual environment (if using UV)
source .venv/bin/activate  # Linux/Mac
# or
.venv\Scripts\activate  # Windows

# Run commands
python main.py <command>
```

## Results

Detailed implementation documentation and performance metrics are available in `results/results.md`.

## License

[Add license information if applicable]

