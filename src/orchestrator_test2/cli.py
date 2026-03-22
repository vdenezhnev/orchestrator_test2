"""
Command-line interface for data export operations.
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

from .export import save_to_csv, save_to_json


def parse_args(args: Optional[List[str]] = None) -> argparse.Namespace:
    """
    Parse command-line arguments.

    Args:
        args: List of arguments to parse (default: sys.argv[1:]).

    Returns:
        Parsed arguments namespace.
    """
    parser = argparse.ArgumentParser(
        prog="orchestrator-export",
        description="Export data to various formats (CSV, JSON, PostgreSQL).",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Export to CSV
  orchestrator-export --input data.json --output result.csv --format csv
  
  # Export to JSON
  orchestrator-export --input data.json --output result.json --format json
  
  # Export to PostgreSQL
  orchestrator-export --input data.json --format postgres --db-host localhost --db-name mydb --table results
        """,
    )

    parser.add_argument(
        "--input",
        "-i",
        type=str,
        required=True,
        help="Path to input JSON file containing data to export.",
    )

    parser.add_argument(
        "--output",
        "-o",
        type=str,
        help="Path to output file (required for csv and json formats).",
    )

    parser.add_argument(
        "--format",
        "-f",
        type=str,
        choices=["csv", "json", "postgres"],
        default="json",
        help="Output format: csv, json, or postgres (default: json).",
    )

    db_group = parser.add_argument_group("PostgreSQL options")
    db_group.add_argument(
        "--db-host",
        type=str,
        default="localhost",
        help="Database host (default: localhost).",
    )
    db_group.add_argument(
        "--db-port",
        type=int,
        default=5432,
        help="Database port (default: 5432).",
    )
    db_group.add_argument(
        "--db-name",
        type=str,
        default="postgres",
        help="Database name (default: postgres).",
    )
    db_group.add_argument(
        "--db-user",
        type=str,
        default="postgres",
        help="Database user (default: postgres).",
    )
    db_group.add_argument(
        "--db-password",
        type=str,
        default="",
        help="Database password.",
    )
    db_group.add_argument(
        "--db-connection-string",
        type=str,
        help="Full database connection string (overrides other db options).",
    )
    db_group.add_argument(
        "--table",
        type=str,
        help="Table name for PostgreSQL export.",
    )
    db_group.add_argument(
        "--if-exists",
        type=str,
        choices=["append", "replace", "fail"],
        default="append",
        help="What to do if table exists (default: append).",
    )

    return parser.parse_args(args)


def load_input_data(path: str) -> List[Dict[str, Any]]:
    """
    Load data from a JSON input file.

    Args:
        path: Path to the JSON file.

    Returns:
        Loaded data as a list of dictionaries.

    Raises:
        FileNotFoundError: If the file doesn't exist.
        json.JSONDecodeError: If the file contains invalid JSON.
        ValueError: If the data format is not supported.
    """
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    if isinstance(data, dict):
        data = [data]
    elif not isinstance(data, list):
        raise ValueError(f"Unsupported data format: expected list or dict, got {type(data)}")

    return data


def main(args: Optional[List[str]] = None) -> int:
    """
    Main entry point for the CLI.

    Args:
        args: Command-line arguments (default: sys.argv[1:]).

    Returns:
        Exit code (0 for success, 1 for error).
    """
    parsed = parse_args(args)

    try:
        data = load_input_data(parsed.input)
        print(f"Loaded {len(data)} record(s) from {parsed.input}")

        if parsed.format == "csv":
            if not parsed.output:
                print("Error: --output is required for CSV format", file=sys.stderr)
                return 1
            save_to_csv(data, parsed.output)
            print(f"Data saved to {parsed.output}")

        elif parsed.format == "json":
            if not parsed.output:
                print("Error: --output is required for JSON format", file=sys.stderr)
                return 1
            save_to_json(data, parsed.output)
            print(f"Data saved to {parsed.output}")

        elif parsed.format == "postgres":
            if not parsed.table:
                print("Error: --table is required for PostgreSQL format", file=sys.stderr)
                return 1

            try:
                from .db import create_db_engine, save_to_postgres
            except ImportError:
                print(
                    "Error: SQLAlchemy is not installed. "
                    "Install it with: pip install sqlalchemy psycopg2-binary",
                    file=sys.stderr,
                )
                return 1

            engine = create_db_engine(
                host=parsed.db_host,
                port=parsed.db_port,
                database=parsed.db_name,
                user=parsed.db_user,
                password=parsed.db_password,
                connection_string=parsed.db_connection_string,
            )
            rows = save_to_postgres(
                data,
                parsed.table,
                engine,
                if_exists=parsed.if_exists,
            )
            print(f"Inserted {rows} row(s) into table '{parsed.table}'")

        return 0

    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON in input file: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
