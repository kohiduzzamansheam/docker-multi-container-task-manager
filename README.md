# Multi-Container Task Manager with Docker Compose

A containerized Task Manager REST API built using Python Flask and PostgreSQL. The application uses Docker Compose to orchestrate multiple services, Docker networking for service discovery, PostgreSQL health checks, and named volumes for persistent database storage.


The main purpose of this project is to understand how the containers communicate, how PostgreSQL stores data, why a named volume is important and how to troubleshoot the application.

By the end, you'll have a portfolio project demonstrating practical knowledge of Docker Compose, container networking, PostgreSQL, environment variables, health checks, and persistent storage.

## Project Overview

This project demonstrates how to deploy a multi-container application using Docker Compose.

The application provides REST API endpoints for creating, retrieving, updating, and deleting tasks. PostgreSQL stores the application data independently of the API container.

### Architecture

```mermaid
flowchart TB
    A["Browser / curl"]
    B["Flask API Container"]
    C["PostgreSQL Container"]
    D[("postgres_data Volume")]

    A -->|"localhost:8080"| B
    B -->|"Docker network: db:5432"| C
    C --> D
```

### Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Application development |
| Flask | REST API framework |
| Flask-SQLAlchemy | Database ORM |
| PostgreSQL 17 | Relational database |
| Docker | Containerization |
| Docker Compose | Multi-container orchestration |
| Gunicorn | WSGI application server |
| Docker volumes | Persistent database storage |

## Features

- Create new tasks.
- Retrieve all tasks.
- Retrieve an individual task.
- Update task status.
- Delete tasks.
- PostgreSQL database integration.
- Environment-based configuration.
- Internal Docker network communication.
- PostgreSQL health checks.
- Persistent database storage using named volumes.
- Non-root API container execution.

## Project Structure

```text
docker-multi-container-task-manager/
│
├── app.py
├── requirements.txt
├── Dockerfile
├── compose.yaml
├── .env.example
├── .gitignore
├── .dockerignore
└── README.md
```

## Application Configuration

Clone the repository:

```bash
git clone https://github.com/kohiduzzamansheam/docker-multi-container-task-manager.git

cd docker-multi-container-task-manager
```

Create the local environment file:

```bash
cp .env.example .env
```

Edit `.env` and configure your local database credentials:

```env
DB_NAME=tasks
DB_USER=taskuser
DB_PASSWORD=YOUR_LOCAL_PASSWORD
```

The `.env` file is excluded from Git.

## Running the Application

Ensure Docker Desktop is running.

Validate the Docker Compose configuration:

```bash
docker compose config
```

Build and start the services:

```bash
docker compose up --build -d
```

Check the containers:

```bash
docker compose ps
```

View application logs:

```bash
docker compose logs -f api
```

View database logs:

```bash
docker compose logs -f db
```

## API Endpoints

Base URL:

```text
http://localhost:8080
```

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API information |
| GET | `/health` | Application health check |
| GET | `/ready` | Database connectivity check |
| GET | `/api/tasks` | Retrieve all tasks |
| GET | `/api/tasks/<id>` | Retrieve a specific task |
| POST | `/api/tasks` | Create a task |
| PATCH | `/api/tasks/<id>` | Update task status |
| DELETE | `/api/tasks/<id>` | Delete a task |

### Create a Task

```bash
curl -X POST http://localhost:8080/api/tasks \
-H "Content-Type: application/json" \
-d '{
  "title": "Learn Docker Compose",
  "description": "Practice multi-container orchestration",
  "status": "pending"
}'
```

### Retrieve Tasks

```bash
curl http://localhost:8080/api/tasks
```

### Update Task Status

```bash
curl -X PATCH http://localhost:8080/api/tasks/1 \
-H "Content-Type: application/json" \
-d '{
  "status": "completed"
}'
```

### Delete a Task

```bash
curl -X DELETE http://localhost:8080/api/tasks/1
```

## Database Access

Connect to PostgreSQL inside the database container:

```bash
docker compose exec db psql -U taskuser -d tasks
```

Inspect the task table:

```sql
SELECT * FROM task;
```

Exit PostgreSQL:

```sql
\q
```

## Docker Networking

The API and PostgreSQL services communicate through the Docker Compose default network.

The API connects to PostgreSQL using:

```text
Host: db
Port: 5432
```

The database port is not published to the host machine. Only the Flask API is exposed through port 8080.

## Persistent Storage

PostgreSQL data is stored in a Docker named volume:

```yaml
volumes:
  - postgres_data:/var/lib/postgresql/data
```

This allows database records to survive container replacement.

To stop and remove containers:

```bash
docker compose down
```

To start the application again:

```bash
docker compose up -d
```

Previously stored tasks should remain available.

**Warning:** Avoid `docker compose down -v` unless you intentionally want to delete the Compose-managed database volume.

## Useful Docker Commands

```bash
# Validate configuration
docker compose config

# Build and start services
docker compose up --build -d

# Check services
docker compose ps

# Follow API logs
docker compose logs -f api

# Follow database logs
docker compose logs -f db

# Access API container
docker compose exec api sh

# Access PostgreSQL
docker compose exec db sh

# Stop and remove containers
docker compose down

# List Docker volumes
docker volume ls

# List Docker networks
docker network ls
```
