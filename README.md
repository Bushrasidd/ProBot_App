# FastAPI Project - Backend

## Quick Start

Set up the development environment and run the application:

```bash
# Create virtual environment
python -m venv v

# Activate virtual environment (Windows)
v\scripts\activate

# Install Poetry
pip install poetry

# Install dependencies
poetry install

# Run the application (default port 8000)
uvicorn app.main:app --reload

# Run on custom port 9000
uvicorn app.main:app --reload --port 9000

# Run on all interfaces with custom port and reload
uvicorn app.main:app --host 0.0.0.0 --port 9000 --reload
```
