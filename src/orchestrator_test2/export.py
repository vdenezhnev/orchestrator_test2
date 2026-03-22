"""
Export functions for saving data to CSV and JSON formats.
"""

import csv
import json
from pathlib import Path
from typing import Any, Dict, List, Union


def save_to_csv(
    data: Union[List[Dict[str, Any]], List[List[Any]]],
    path: Union[str, Path],
    headers: List[str] = None,
    encoding: str = "utf-8",
) -> None:
    """
    Save data to a CSV file.

    Args:
        data: Data to save. Can be a list of dictionaries or a list of lists.
        path: Path to the output CSV file.
        headers: Optional list of column headers. Required if data is a list of lists.
                 If data is a list of dicts, headers are extracted from the first dict.
        encoding: File encoding (default: utf-8).

    Raises:
        ValueError: If data is empty or headers are missing for list-of-lists data.
        TypeError: If data format is not supported.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    if not data:
        raise ValueError("Data cannot be empty")

    if isinstance(data[0], dict):
        fieldnames = headers or list(data[0].keys())
        with open(path, "w", newline="", encoding=encoding) as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(data)
    elif isinstance(data[0], (list, tuple)):
        if headers is None:
            raise ValueError("Headers are required for list-of-lists data")
        with open(path, "w", newline="", encoding=encoding) as f:
            writer = csv.writer(f)
            writer.writerow(headers)
            writer.writerows(data)
    else:
        raise TypeError(f"Unsupported data type: {type(data[0])}")


def save_to_json(
    data: Any,
    path: Union[str, Path],
    indent: int = 2,
    encoding: str = "utf-8",
    ensure_ascii: bool = False,
) -> None:
    """
    Save data to a JSON file.

    Args:
        data: Any JSON-serializable data.
        path: Path to the output JSON file.
        indent: Indentation level for pretty-printing (default: 2).
        encoding: File encoding (default: utf-8).
        ensure_ascii: If True, escape non-ASCII characters (default: False).

    Raises:
        TypeError: If data is not JSON-serializable.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, "w", encoding=encoding) as f:
        json.dump(data, f, indent=indent, ensure_ascii=ensure_ascii)
