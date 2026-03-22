"""Tests for the main module."""

from orchestrator_test2 import __version__
from orchestrator_test2.main import main


def test_version() -> None:
    """Test that version is defined."""
    assert __version__ == "0.1.0"


def test_main(capsys) -> None:
    """Test main function output."""
    main()
    captured = capsys.readouterr()
    assert "Orchestrator Test2" in captured.out
    assert "Application started successfully" in captured.out
