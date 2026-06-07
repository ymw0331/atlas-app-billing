# Atlas App - Network

A FastAPI-based microservice for managing billing inventory within the ATLAS Atlas platform. This service handles billing allocation and client assignments.

## Features

- **Billing Management**: Create, read, update, and delete billing inventory with tier and amount specifications
- **Client Assignment**: Assign and track billing allocations to clients
- **Filtering & Querying**: Advanced filtering by billing tier and client assignments
- **Async/Await**: Built with async Python for high-performance concurrent operations
- **Database Integration**: PostgreSQL database with SQLAlchemy and SQLModel ORM
- **Temporal Workflows**: Background task orchestration using Temporal.io
- **RESTful APIs**: Well-structured REST endpoints with automatic OpenAPI documentation
- **Docker Support**: Containerized deployment for easy scaling and management

## Tech Stack

- **Framework**: FastAPI 0.124.2
- **Language**: Python 3.13
- **Database**: PostgreSQL (via asyncpg)
- **ORM**: SQLModel 0.0.27 / SQLAlchemy 2.0.45
- **Workflow Engine**: Temporal.io 1.20.0
- **ASGI Server**: Uvicorn 0.38.0
- **Logging**: Loguru 0.7.3
- **Configuration**: Pydantic Settings with .env support

## Prerequisites

- Python 3.13+
- PostgreSQL database
- Temporal server (for workflow functionality)
- pip package manager

## Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd atlas-app-network
```

### 2. Create Virtual Environment

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

## Configuration

Create a `.env` file in the project root with the following configuration:

```env
DB_HOST_WITH_PORT=localhost:5432
DB_NAME=your_database_name
DB_USER=your_database_user
DB_PASSWORD=your_database_password
```

### Configuration Parameters

- `DB_HOST_WITH_PORT`: Database host and port
- `DB_NAME`: PostgreSQL database name
- `DB_USER`: Database username
- `DB_PASSWORD`: Database password (retrieved from atlas-app-identity in production)

## Running the Application

### Development Mode

#### Start API Server

```bash
fastapi run app/main.py
```

Or using uvicorn directly:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

#### Start Temporal Worker

In a separate terminal:

```bash
python app/main_worker.py
```

### Production Mode (Docker)

#### Build Docker Image

```bash
docker build -t atlas-app-network .
```

#### Run Container

```bash
docker run -d --name atlas-app-network -p 80:80 atlas-app-network
```

The startup script will automatically start both the API server and the Temporal worker process.

## API Documentation

Once the server is running, access the interactive API documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI Schema**: http://localhost:8000/openapi.json

### Available Endpoints

#### Billing

- `POST /billing/v1/` - Create a new billing
- `GET /billing/v1/{billing_id}` - Get billing by ID
- `GET /billing/v1/` - List all billing (with pagination and filtering)
  - Query parameters: `skip`, `limit`, `billing_tier`, `client_id`
- `PUT /billing/v1/{billing_id}` - Update billing information
- `DELETE /billing/v1/{billing_id}` - Delete billing
- `GET /billing/v1/client/{client_id}` - Get all billing assigned to a specific client
- `GET /billing/v1/unassigned/list` - Get all unassigned billing


## Project Structure

```
atlas-app-billing/
├── app/
│   ├── apis/                    # API route handlers
│   │   ├── billing_apis.py
│   │   └── __init__.py
│   ├── configs/                 # Configuration management
│   │   └── configs.py
│   ├── entities/                # Data models
│   │   ├── billing.py
│   │   └── __init__.py
│   ├── repositories/            # Database access layer
│   │   ├── billing_repository.py
│   │   └── database.py          # Database connection
│   ├── workflow/                # Temporal workflows & activities
│   │   ├── billing_activities.py
│   │   ├── billing_workflows.py
│   │   └── __init__.py
│   ├── main.py                  # FastAPI application entry point
│   └── main_worker.py           # Temporal worker
├── tests/                       # Test suite
│   └── conftest.py
├── alembic_autoddl/             # Auto-generated DDL migrations (schema changes)
│   ├── versions/                # Auto-generated migration scripts
│   ├── env.py                   # Migration environment config
│   └── README.md                # Detailed auto-DDL documentation
├── alembic_manual/              # Manual migrations (data operations)
│   ├── versions/                # Manually created migration scripts
│   ├── env.py                   # Migration environment config
│   └── README.md                # Detailed manual migration documentation
├── .env                         # Environment configuration (not in repo)
├── alembic.ini                  # Alembic configuration for both configurations
├── Dockerfile                   # Docker container definition
├── startup.sh                   # Container startup script
├── requirements.txt             # Python dependencies
└── pytest.ini                   # Pytest configuration
```

## Development

### Running Tests

```bash
pytest
```

Run with coverage:

```bash
pytest --cov=app tests/
```

### Code Style

This project follows Python best practices with:
- Type hints for better IDE support
- Async/await patterns for concurrent operations
- Repository pattern for data access
- Clean separation of concerns

## Database Management

The application automatically initializes the database on startup. The database schema is managed through SQLModel entities defined in the shared entities package.

### Database Connection

The application uses connection pooling with asyncpg for optimal performance. Database sessions are managed per request using FastAPI's dependency injection.

### Database Migrations with Alembic

This project uses Alembic for database migrations with a **dual-configuration approach**:

- **`alembic_autoddl/`**: Auto-generated schema migrations (DDL) - CI/CD automatically generates migrations when you update SQLModel entities
- **`alembic_manual/`**: Manually created data migrations (DML) - For data operations, backfills, cleanup, seeding, etc.

Each configuration maintains its own version table:
- `alembic_version_autoddl` - tracks auto-generated schema migrations
- `alembic_version_manual` - tracks manual data migrations

**For detailed documentation, refer to:**
- [alembic_autoddl/README.md](alembic_autoddl/README.md) - Complete guide for auto-generated schema migrations
- [alembic_manual/README.md](alembic_manual/README.md) - Complete guide for manual data migrations

#### Quick Reference

**Auto-DDL (Schema Changes):**
- Update your SQLModel entity
- Update `alembic_autoddl/env.py` to import and register the model
- Commit and push - CI/CD will auto-generate the migration
- CI/CD runs fresh migration generation, upgrade, and `ensure_version`
- SQLModel handles schema difference detection
- Review and merge the pull request

**Manual (Data Operations):**
```bash
# Create a manual migration
alembic -n alembic_manual revision -m "descriptive message"

# Edit the generated file to add your data operations
# Apply the migration
alembic -n alembic_manual upgrade head
```

**Deployment Order:**
```bash
# Always apply auto-DDL migrations first
alembic -n alembic_autoddl upgrade head

# Then apply manual migrations
alembic -n alembic_manual upgrade head
```

## Temporal Workflows

The service includes Temporal workflows for:
- Billing orchestration
- Background task processing
- Asynchronous operations

The worker process (`main_worker.py`) must be running to execute these workflows. The startup script ensures the worker automatically restarts if it crashes.

## Monitoring and Logging

- **Logging**: Structured logging with Loguru
- **Health Check**: Root endpoint (`/`) returns service status
- **API Docs**: Built-in FastAPI documentation for all endpoints

## Dependencies

### Core Dependencies

- `fastapi[standard]` - Web framework with built-in validation
- `temporalio` - Workflow orchestration
- `sqlmodel` - SQL ORM with Pydantic integration
- `asyncpg` - Async PostgreSQL driver
- `loguru` - Advanced logging
- `cryptography` - Security utilities
- `pydantic-settings` - Configuration management

### Shared Packages

- `atlas-shared-app` - Common data models

## Contributing

1. Create a feature branch
2. Make your changes
3. Add/update tests
4. Ensure all tests pass
5. Submit a pull request

## License

[Add your license information here]

## Support

For issues, questions, or contributions, please contact the development team.
