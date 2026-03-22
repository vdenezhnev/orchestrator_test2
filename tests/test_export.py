"""
Tests for export module (save_to_csv and save_to_json functions).
"""

import csv
import json
import os
import tempfile
from pathlib import Path

import pytest

import sys
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from orchestrator_test2.export import save_to_csv, save_to_json


class TestSaveToCsv:
    """Tests for save_to_csv function."""

    def test_save_dict_list(self, tmp_path):
        """Test saving a list of dictionaries to CSV."""
        data = [
            {"name": "Alice", "age": 30, "city": "Moscow"},
            {"name": "Bob", "age": 25, "city": "SPb"},
        ]
        output_path = tmp_path / "output.csv"
        
        save_to_csv(data, output_path)
        
        assert output_path.exists()
        with open(output_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
            assert len(rows) == 2
            assert rows[0]["name"] == "Alice"
            assert rows[1]["city"] == "SPb"

    def test_save_list_of_lists(self, tmp_path):
        """Test saving a list of lists to CSV."""
        data = [
            ["Alice", 30, "Moscow"],
            ["Bob", 25, "SPb"],
        ]
        headers = ["name", "age", "city"]
        output_path = tmp_path / "output.csv"
        
        save_to_csv(data, output_path, headers=headers)
        
        assert output_path.exists()
        with open(output_path, "r", encoding="utf-8") as f:
            reader = csv.reader(f)
            rows = list(reader)
            assert rows[0] == headers
            assert rows[1] == ["Alice", "30", "Moscow"]

    def test_empty_data_raises_error(self, tmp_path):
        """Test that empty data raises ValueError."""
        output_path = tmp_path / "output.csv"
        
        with pytest.raises(ValueError, match="Data cannot be empty"):
            save_to_csv([], output_path)

    def test_list_without_headers_raises_error(self, tmp_path):
        """Test that list of lists without headers raises ValueError."""
        data = [["Alice", 30]]
        output_path = tmp_path / "output.csv"
        
        with pytest.raises(ValueError, match="Headers are required"):
            save_to_csv(data, output_path)

    def test_creates_parent_directories(self, tmp_path):
        """Test that parent directories are created automatically."""
        data = [{"name": "Test"}]
        output_path = tmp_path / "nested" / "dir" / "output.csv"
        
        save_to_csv(data, output_path)
        
        assert output_path.exists()

    def test_custom_headers_order_for_dict(self, tmp_path):
        """Test that custom headers define column order for dict data."""
        data = [{"name": "Alice", "age": 30, "city": "Moscow"}]
        headers = ["city", "name", "age"]
        output_path = tmp_path / "output.csv"
        
        save_to_csv(data, output_path, headers=headers)
        
        with open(output_path, "r", encoding="utf-8") as f:
            reader = csv.reader(f)
            header_row = next(reader)
            assert header_row == headers


class TestSaveToJson:
    """Tests for save_to_json function."""

    def test_save_dict(self, tmp_path):
        """Test saving a dictionary to JSON."""
        data = {"name": "Alice", "age": 30}
        output_path = tmp_path / "output.json"
        
        save_to_json(data, output_path)
        
        assert output_path.exists()
        with open(output_path, "r", encoding="utf-8") as f:
            loaded = json.load(f)
            assert loaded == data

    def test_save_list(self, tmp_path):
        """Test saving a list to JSON."""
        data = [{"name": "Alice"}, {"name": "Bob"}]
        output_path = tmp_path / "output.json"
        
        save_to_json(data, output_path)
        
        with open(output_path, "r", encoding="utf-8") as f:
            loaded = json.load(f)
            assert loaded == data

    def test_indent_formatting(self, tmp_path):
        """Test that indentation is applied."""
        data = {"key": "value"}
        output_path = tmp_path / "output.json"
        
        save_to_json(data, output_path, indent=4)
        
        with open(output_path, "r", encoding="utf-8") as f:
            content = f.read()
            assert "    " in content

    def test_unicode_characters(self, tmp_path):
        """Test that unicode characters are preserved."""
        data = {"name": "Алиса", "city": "Москва"}
        output_path = tmp_path / "output.json"
        
        save_to_json(data, output_path, ensure_ascii=False)
        
        with open(output_path, "r", encoding="utf-8") as f:
            content = f.read()
            assert "Алиса" in content
            assert "Москва" in content

    def test_creates_parent_directories(self, tmp_path):
        """Test that parent directories are created automatically."""
        data = {"name": "Test"}
        output_path = tmp_path / "nested" / "dir" / "output.json"
        
        save_to_json(data, output_path)
        
        assert output_path.exists()

    def test_non_serializable_raises_error(self, tmp_path):
        """Test that non-serializable data raises TypeError."""
        output_path = tmp_path / "output.json"
        
        class NonSerializable:
            pass
        
        with pytest.raises(TypeError):
            save_to_json(NonSerializable(), output_path)
