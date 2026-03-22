"""
Tests for CLI module.
"""

import json
import csv
from pathlib import Path

import pytest

import sys
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from orchestrator_test2.cli import main, parse_args, load_input_data


class TestParseArgs:
    """Tests for argument parsing."""

    def test_required_input(self):
        """Test that --input is required."""
        with pytest.raises(SystemExit):
            parse_args([])

    def test_default_format(self):
        """Test that default format is json."""
        args = parse_args(["--input", "data.json"])
        assert args.format == "json"

    def test_format_csv(self):
        """Test --format csv."""
        args = parse_args(["--input", "data.json", "--format", "csv"])
        assert args.format == "csv"

    def test_format_postgres(self):
        """Test --format postgres."""
        args = parse_args(["--input", "data.json", "--format", "postgres"])
        assert args.format == "postgres"

    def test_invalid_format(self):
        """Test that invalid format raises error."""
        with pytest.raises(SystemExit):
            parse_args(["--input", "data.json", "--format", "xml"])

    def test_postgres_options(self):
        """Test PostgreSQL options parsing."""
        args = parse_args([
            "--input", "data.json",
            "--format", "postgres",
            "--db-host", "db.example.com",
            "--db-port", "5433",
            "--db-name", "mydb",
            "--db-user", "admin",
            "--db-password", "secret",
            "--table", "results",
        ])
        assert args.db_host == "db.example.com"
        assert args.db_port == 5433
        assert args.db_name == "mydb"
        assert args.db_user == "admin"
        assert args.db_password == "secret"
        assert args.table == "results"

    def test_if_exists_options(self):
        """Test --if-exists options."""
        for option in ["append", "replace", "fail"]:
            args = parse_args([
                "--input", "data.json",
                "--format", "postgres",
                "--if-exists", option,
            ])
            assert args.if_exists == option


class TestLoadInputData:
    """Tests for load_input_data function."""

    def test_load_list(self, tmp_path):
        """Test loading a JSON list."""
        data = [{"name": "Alice"}, {"name": "Bob"}]
        input_path = tmp_path / "input.json"
        input_path.write_text(json.dumps(data))
        
        result = load_input_data(str(input_path))
        assert result == data

    def test_load_dict_converts_to_list(self, tmp_path):
        """Test that a single dict is converted to list."""
        data = {"name": "Alice"}
        input_path = tmp_path / "input.json"
        input_path.write_text(json.dumps(data))
        
        result = load_input_data(str(input_path))
        assert result == [data]

    def test_file_not_found(self):
        """Test that missing file raises FileNotFoundError."""
        with pytest.raises(FileNotFoundError):
            load_input_data("/nonexistent/path.json")

    def test_invalid_json(self, tmp_path):
        """Test that invalid JSON raises error."""
        input_path = tmp_path / "input.json"
        input_path.write_text("not valid json")
        
        with pytest.raises(json.JSONDecodeError):
            load_input_data(str(input_path))


class TestMainCli:
    """Integration tests for main CLI function."""

    def test_export_to_json(self, tmp_path):
        """Test exporting to JSON via CLI."""
        input_data = [{"name": "Alice", "age": 30}]
        input_path = tmp_path / "input.json"
        input_path.write_text(json.dumps(input_data))
        output_path = tmp_path / "output.json"
        
        result = main([
            "--input", str(input_path),
            "--output", str(output_path),
            "--format", "json",
        ])
        
        assert result == 0
        assert output_path.exists()
        with open(output_path) as f:
            assert json.load(f) == input_data

    def test_export_to_csv(self, tmp_path):
        """Test exporting to CSV via CLI."""
        input_data = [{"name": "Alice", "age": 30}]
        input_path = tmp_path / "input.json"
        input_path.write_text(json.dumps(input_data))
        output_path = tmp_path / "output.csv"
        
        result = main([
            "--input", str(input_path),
            "--output", str(output_path),
            "--format", "csv",
        ])
        
        assert result == 0
        assert output_path.exists()
        with open(output_path) as f:
            reader = csv.DictReader(f)
            rows = list(reader)
            assert len(rows) == 1
            assert rows[0]["name"] == "Alice"

    def test_csv_without_output_fails(self, tmp_path):
        """Test that CSV format without --output fails."""
        input_path = tmp_path / "input.json"
        input_path.write_text(json.dumps([{"name": "Test"}]))
        
        result = main([
            "--input", str(input_path),
            "--format", "csv",
        ])
        
        assert result == 1

    def test_json_without_output_fails(self, tmp_path):
        """Test that JSON format without --output fails."""
        input_path = tmp_path / "input.json"
        input_path.write_text(json.dumps([{"name": "Test"}]))
        
        result = main([
            "--input", str(input_path),
            "--format", "json",
        ])
        
        assert result == 1

    def test_postgres_without_table_fails(self, tmp_path):
        """Test that postgres format without --table fails."""
        input_path = tmp_path / "input.json"
        input_path.write_text(json.dumps([{"name": "Test"}]))
        
        result = main([
            "--input", str(input_path),
            "--format", "postgres",
        ])
        
        assert result == 1

    def test_missing_input_file(self, tmp_path):
        """Test that missing input file returns error."""
        result = main([
            "--input", "/nonexistent/path.json",
            "--output", str(tmp_path / "output.json"),
            "--format", "json",
        ])
        
        assert result == 1
