"""Main entry point for the application."""

from orchestrator_test2 import __version__


def main() -> None:
    """Run the main application."""
    print(f"Orchestrator Test2 v{__version__}")
    print("Application started successfully!")


if __name__ == "__main__":
    main()
