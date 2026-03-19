# IT Sonix People Tracker

A FastAPI backend to remember people you've met at IT Sonix. Backed by a PostgreSQL database running in Docker.

---

## Project Structure

```
FastApi-project-1/
├── main.py              # FastAPI app & all endpoints
├── pydantic_model.py    # Request body schemas (UserCreate, UserUpdate)
├── init.sql             # SQL to create the users table on first DB start
├── docker-compose.yml   # Spins up the PostgreSQL container
├── Dockerfile           # Builds the FastAPI app image
├── requirements.txt     # Python dependencies
└── README.md
```

---

## Prerequisites

- Python 3.12+
- Docker & Docker Compose

---

## Setup

### 1. Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Create a `.env` file

In the `FastApi-project-1/` directory, create a `.env` file with the following:

```env
POSTGRES_USER=myuser
POSTGRES_PASSWORD=mypassword
POSTGRES_DB=mydatabase
```

### 4. Start the PostgreSQL database with Docker

```bash
docker compose up -d
```

This will:
- Pull the `postgres:16` image
- Create the container `fastapi_postgres_db`
- Run `init.sql` automatically to create the `users` table on first start
- Expose Postgres on port `5432`

### 5. Run the FastAPI server

```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`.

Interactive API docs (Swagger UI): `http://localhost:8000/docs`

---

## API Endpoints

| Method | Endpoint              | Description              |
|--------|-----------------------|--------------------------|
| GET    | `/`                   | Health check             |
| GET    | `/load_persons`       | Load all persons         |
| POST   | `/persons`            | Add a new person         |
| POST   | `/persons/{id}`       | Update an existing person|

---

## curl Examples

### Add a new person (only first & last name required)

```bash
curl -s -X POST http://localhost:8000/persons \
  -H "Content-Type: application/json" \
  -d '{"first_name": "Sara", "last_name": "Detlef"}'
```

### Add a person with all fields

```bash
curl -s -X POST http://localhost:8000/persons \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "Alice",
    "last_name": "Smith",
    "position": "KI Advanced Developer",
    "birth_date": "1988-05-19",
    "comment": "very nice"
  }'
```

### Load all persons

```bash
curl -s http://localhost:8000/load_persons | python3 -m json.tool
```

### Update a person (partial update — only send fields you want to change)

```bash
curl -s -X POST http://localhost:8000/persons/1 \
  -H "Content-Type: application/json" \
  -d '{"birth_date": "1988-05-19"}'
```

---

## Inspecting the Database Directly

### List all tables

```bash
docker exec -it fastapi_postgres_db psql -U myuser -d mydatabase -c "\dt"
```

### Describe the users table schema

```bash
docker exec -it fastapi_postgres_db psql -U myuser -d mydatabase -c "\d users"
```

### Show all rows

```bash
docker exec -it fastapi_postgres_db psql -U myuser -d mydatabase -c "SELECT * FROM users ORDER BY id;"
```

### Pretty (expanded) output

```bash
docker exec -it fastapi_postgres_db psql -U myuser -d mydatabase -c "\x on; SELECT * FROM users;"
```

---

## Stopping the Stack

```bash
docker compose down
```

To also remove the persistent database volume:

```bash
docker compose down -v
```

