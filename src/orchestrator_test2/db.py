"""
Optional PostgreSQL database module using SQLAlchemy.

This module provides functionality to save data to a PostgreSQL database.
SQLAlchemy must be installed separately: pip install sqlalchemy psycopg2-binary
"""

from typing import Any, Dict, List, Optional

try:
    from sqlalchemy import (
        Column,
        Integer,
        MetaData,
        String,
        Table,
        Text,
        create_engine,
        inspect,
    )
    from sqlalchemy.engine import Engine
    from sqlalchemy.orm import sessionmaker

    SQLALCHEMY_AVAILABLE = True
except ImportError:
    SQLALCHEMY_AVAILABLE = False
    Engine = None


class DatabaseConnectionError(Exception):
    """Raised when database connection fails."""

    pass


class DatabaseNotAvailableError(Exception):
    """Raised when SQLAlchemy is not installed."""

    pass


def check_sqlalchemy_available() -> None:
    """Check if SQLAlchemy is available."""
    if not SQLALCHEMY_AVAILABLE:
        raise DatabaseNotAvailableError(
            "SQLAlchemy is not installed. Install it with: "
            "pip install sqlalchemy psycopg2-binary"
        )


def create_db_engine(
    host: str = "localhost",
    port: int = 5432,
    database: str = "postgres",
    user: str = "postgres",
    password: str = "",
    connection_string: Optional[str] = None,
) -> "Engine":
    """
    Create a SQLAlchemy engine for PostgreSQL.

    Args:
        host: Database host (default: localhost).
        port: Database port (default: 5432).
        database: Database name (default: postgres).
        user: Database user (default: postgres).
        password: Database password.
        connection_string: Full connection string. If provided, other parameters are ignored.

    Returns:
        SQLAlchemy Engine instance.

    Raises:
        DatabaseNotAvailableError: If SQLAlchemy is not installed.
        DatabaseConnectionError: If connection fails.
    """
    check_sqlalchemy_available()

    if connection_string:
        url = connection_string
    else:
        url = f"postgresql://{user}:{password}@{host}:{port}/{database}"

    try:
        engine = create_engine(url)
        with engine.connect():
            pass
        return engine
    except Exception as e:
        raise DatabaseConnectionError(f"Failed to connect to database: {e}")


def save_to_postgres(
    data: List[Dict[str, Any]],
    table_name: str,
    engine: "Engine",
    if_exists: str = "append",
    schema: Optional[str] = None,
) -> int:
    """
    Save data to a PostgreSQL table.

    Args:
        data: List of dictionaries to save. Each dict represents a row.
        table_name: Name of the target table.
        engine: SQLAlchemy Engine instance.
        if_exists: What to do if table exists. Options:
                   - 'append': Insert new rows (default)
                   - 'replace': Drop and recreate table
                   - 'fail': Raise error if table exists
        schema: Database schema (default: None, uses default schema).

    Returns:
        Number of rows inserted.

    Raises:
        DatabaseNotAvailableError: If SQLAlchemy is not installed.
        ValueError: If data is empty or invalid.
    """
    check_sqlalchemy_available()

    if not data:
        raise ValueError("Data cannot be empty")

    if not isinstance(data[0], dict):
        raise TypeError("Data must be a list of dictionaries")

    metadata = MetaData(schema=schema)
    inspector = inspect(engine)

    table_exists = inspector.has_table(table_name, schema=schema)

    if table_exists and if_exists == "fail":
        raise ValueError(f"Table '{table_name}' already exists")

    if table_exists and if_exists == "replace":
        existing_table = Table(table_name, metadata, autoload_with=engine, schema=schema)
        existing_table.drop(engine)
        table_exists = False

    if not table_exists:
        columns = [Column("id", Integer, primary_key=True, autoincrement=True)]
        sample = data[0]
        for key, value in sample.items():
            if isinstance(value, int):
                columns.append(Column(key, Integer))
            elif isinstance(value, str) and len(value) > 255:
                columns.append(Column(key, Text))
            else:
                columns.append(Column(key, String(255)))

        table = Table(table_name, metadata, *columns, schema=schema)
        metadata.create_all(engine)
    else:
        table = Table(table_name, metadata, autoload_with=engine, schema=schema)

    with engine.begin() as conn:
        conn.execute(table.insert(), data)

    return len(data)


def get_table_data(
    table_name: str,
    engine: "Engine",
    schema: Optional[str] = None,
    limit: Optional[int] = None,
) -> List[Dict[str, Any]]:
    """
    Retrieve data from a PostgreSQL table.

    Args:
        table_name: Name of the table to query.
        engine: SQLAlchemy Engine instance.
        schema: Database schema (default: None).
        limit: Maximum number of rows to return (default: None, returns all).

    Returns:
        List of dictionaries, each representing a row.
    """
    check_sqlalchemy_available()

    metadata = MetaData(schema=schema)
    table = Table(table_name, metadata, autoload_with=engine, schema=schema)

    with engine.connect() as conn:
        query = table.select()
        if limit:
            query = query.limit(limit)
        result = conn.execute(query)
        columns = result.keys()
        return [dict(zip(columns, row)) for row in result.fetchall()]
