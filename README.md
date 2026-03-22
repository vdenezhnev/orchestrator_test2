# orchestrator_test2

Test project for orchestrator.

## Requirements

- Python 3.10+
- Docker & Docker Compose (optional, for containerized deployment)

## Quick Start

### Option 1: Using Docker Compose (Recommended)

```bash
# Copy environment file
cp .env.example .env

# Build and run
docker compose up --build

# For development mode with hot reload
docker compose --profile dev up --build
```

### Option 2: Local Development

```bash
# Create virtual environment
python -m venv .venv

# Activate virtual environment
# On Linux/macOS:
source .venv/bin/activate
# On Windows:
# .venv\Scripts\activate

# Install dependencies
pip install -e ".[dev]"

# Or using requirements.txt
pip install -r requirements-dev.txt

# Run the application
python -m orchestrator_test2.main
```

## Development

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=orchestrator_test2 --cov-report=html
```

### Code Quality

```bash
# Format code
black src tests

# Lint code
ruff check src tests

# Type checking
mypy src
```

## Project Structure

```
orchestrator_test2/
├── src/
│   └── orchestrator_test2/
│       ├── __init__.py
│       └── main.py
├── tests/
│   ├── __init__.py
│   └── test_main.py
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
├── requirements.txt
├── requirements-dev.txt
├── .env.example
├── .gitignore
└── README.md
```

## License

MIT
