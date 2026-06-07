# Tests

This directory contains all tests for the atlas-app-billing application, organized to mirror the application structure.

## Structure

```
tests/
├── apis/              # API endpoint tests
│   └── test_billing_apis.py
├── entities/          # Entity model tests
│   └── test_billing.py
├── repositories/      # Repository layer tests
│   └── test_billing_repository.py
├── workflow/          # Workflow tests (to be added)
└── conftest.py        # Shared fixtures and test configuration
```

## Running Tests

### Prerequisites

Install pytest (if not already installed):
```bash
pip install pytest pytest-cov
```

### Run All Tests

```bash
pytest
```

### Run Specific Test Categories

```bash
# Run entity tests
pytest tests/entities/

# Run repository tests
pytest tests/repositories/

# Run API tests
pytest tests/apis/

# Run a specific test file
pytest tests/entities/test_billing.py

# Run a specific test function
pytest tests/entities/test_billing.py::test_billing_creation
```

### Run with Coverage

```bash
pytest --cov=app --cov-report=html
```

This will generate a coverage report in `htmlcov/index.html`.

### Run with Verbose Output

```bash
pytest -v
```

## Test Fixtures

The `conftest.py` file provides shared fixtures used across all tests:

- `engine`: In-memory SQLite database engine for testing
- `session`: Database session for each test
- `client`: FastAPI test client
- `sample_billing`: Sample billing entity for testing

## Writing New Tests

When adding new tests:

1. Follow the existing directory structure (mirror the `app/` folder structure)
2. Name test files with `test_` prefix (e.g., `test_new_feature.py`)
3. Name test functions with `test_` prefix (e.g., `def test_something()`)
4. Use fixtures from `conftest.py` or create new ones as needed
5. Keep tests isolated and independent

## Test Coverage

Current test coverage includes:

- ✅ Entity models (Billing)
- ✅ Repository layer (BillingRepository)
- ✅ API endpoints (Billing APIs)
- ⏳ Workflow tests (to be added)
