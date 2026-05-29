# Document Access Grant Service

A simple, realistic REST API built to manage document access grants. This project is developed as a fresher backend assignment submission, demonstrating practical usage of FastAPI, SQLAlchemy 2.0 (async), and PostgreSQL.

## Tech Stack
- **Framework:** FastAPI
- **Database:** PostgreSQL
- **ORM:** SQLAlchemy 2.0 with asyncpg
- **Migrations:** Alembic
- **Validation:** Pydantic v2
- **Testing:** pytest with pytest-asyncio
- **Containerization:** Docker Compose

## Quick Setup

### 1. Start the Database Container
We use Docker Compose to spin up a PostgreSQL instance.
```bash
docker-compose up -d
```

### 2. Setup Local Environment
Create a virtual environment and install the required dependencies.
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .\.venv\Scripts\activate
pip install -e .[dev]
```

### 3. Run Migrations & Seed Data
Initialize the database tables and seed realistic sample data (users and documents).
```bash
alembic upgrade head
```

### 4. Start the API Server
Run the FastAPI development server.
```bash
uvicorn app.main:app --reload
```
You can now access the interactive API docs at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

## Running Tests
Tests are configured to use the local PostgreSQL database to ensure genuine integration testing.
```bash
pytest -v
```

## Project Flow & Endpoints
The service manages "Grants", which are permission records stating that a specific user (Grantee) has access to a specific Document, given by another user (Creator).

### Seed Data Reference
Use these UUIDs when testing the API:
- **Users:**
  - Alice (Creator): `00000000-0000-0000-0000-000000000001`
  - Bob (Grantee): `00000000-0000-0000-0000-000000000002`
- **Documents:**
  - Q1 Report: `11111111-1111-1111-1111-111111111111`

### 1. Create a Grant (`POST /grants`)
Creates a new access grant. Expiry must be at least 1 minute in the future.
```bash
curl -X POST "http://127.0.0.1:8000/grants" \
     -H "Content-Type: application/json" \
     -d '{
           "document_id": "11111111-1111-1111-1111-111111111111",
           "grantee_id": "00000000-0000-0000-0000-000000000002",
           "creator_id": "00000000-0000-0000-0000-000000000001",
           "permission": "view",
           "expires_at": "2026-12-31T23:59:59Z"
         }'
```

**Sample Response:**
```json
{
  "id": "e2f8c5b1-2e6b-4c0a-9d6c-1e8f2c5a7b4c",
  "document_id": "11111111-1111-1111-1111-111111111111",
  "grantee_id": "00000000-0000-0000-0000-000000000002",
  "creator_id": "00000000-0000-0000-0000-000000000001",
  "permission": "view",
  "created_at": "2026-05-29T10:00:00Z",
  "expires_at": "2026-12-31T23:59:59Z",
  "revoked_at": null
}
```

### 2. List Grants (`GET /grants`)
Fetches all grants.
```bash
curl "http://127.0.0.1:8000/grants"
```

**Sample Response:**
```json
[
  {
    "id": "e2f8c5b1-2e6b-4c0a-9d6c-1e8f2c5a7b4c",
    "document_id": "11111111-1111-1111-1111-111111111111",
    "grantee_id": "00000000-0000-0000-0000-000000000002",
    "creator_id": "00000000-0000-0000-0000-000000000001",
    "permission": "view",
    "created_at": "2026-05-29T10:00:00Z",
    "expires_at": "2026-12-31T23:59:59Z",
    "revoked_at": null
  }
]
```

### 3. Check Grant Status (`GET /grants/{grant_id}/check`)
Verifies if a specific grant is currently active (not revoked, not expired). Note: Use the `id` from the Grant response, not the document_id!
```bash
curl "http://127.0.0.1:8000/grants/YOUR_GRANT_ID_HERE/check"
```

**Sample Response:**
```json
{
  "active": true,
  "permission": "view"
}
```

### 4. Revoke a Grant (`DELETE /grants/{grant_id}`)
Soft-revokes a grant. Only the creator can do this.
```bash
curl -X DELETE "http://127.0.0.1:8000/grants/YOUR_GRANT_ID_HERE?creator_id=00000000-0000-0000-0000-000000000001"
```

**Sample Response:**
```text
HTTP/1.1 204 No Content
```
