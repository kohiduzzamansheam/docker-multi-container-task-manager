import os
from datetime import datetime, timezone
from urllib.parse import quote_plus

from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text


# --------------------------------------------------
# 1. Initialize Flask and SQLAlchemy
# --------------------------------------------------

app = Flask(__name__)
db = SQLAlchemy()


# --------------------------------------------------
# 2. Read database configuration from environment
# --------------------------------------------------

DB_USER = quote_plus(os.environ["DB_USER"])
DB_PASSWORD = quote_plus(os.environ["DB_PASSWORD"])
DB_HOST = os.environ.get("DB_HOST", "db")
DB_PORT = os.environ.get("DB_PORT", "5432")
DB_NAME = quote_plus(os.environ["DB_NAME"])


DATABASE_URL = (
    f"postgresql+psycopg://{DB_USER}:{DB_PASSWORD}"
    f"@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)


app.config["SQLALCHEMY_DATABASE_URI"] = DATABASE_URL
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Check connections before reusing them from the pool.
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "pool_pre_ping": True
}


db.init_app(app)


# --------------------------------------------------
# 3. Define the Task database model
# --------------------------------------------------

ALLOWED_STATUSES = {
    "pending",
    "in_progress",
    "completed"
}


class Task(db.Model):

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    title = db.Column(
        db.String(200),
        nullable=False
    )

    description = db.Column(
        db.Text,
        nullable=True
    )

    status = db.Column(
        db.String(20),
        nullable=False,
        default="pending"
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )

    def to_dict(self):

        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "status": self.status,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat()
        }


# --------------------------------------------------
# 4. Create the database table
# --------------------------------------------------

with app.app_context():
    db.create_all()


# --------------------------------------------------
# 5. API routes
# --------------------------------------------------

@app.get("/")
def home():

    return jsonify({
        "message": "Task Manager API is running",
        "endpoints": {
            "list_tasks": "GET /api/tasks",
            "create_task": "POST /api/tasks",
            "get_task": "GET /api/tasks/<id>",
            "update_task": "PATCH /api/tasks/<id>",
            "delete_task": "DELETE /api/tasks/<id>"
        }
    })


# API health check
@app.get("/health")
def health():

    return jsonify({
        "status": "healthy",
        "service": "task-manager-api"
    }), 200


# Database readiness check
@app.get("/ready")
def readiness():

    try:
        db.session.execute(text("SELECT 1"))

        return jsonify({
            "status": "ready",
            "database": "connected"
        }), 200

    except Exception:

        db.session.rollback()

        app.logger.exception(
            "Database readiness check failed"
        )

        return jsonify({
            "status": "not ready",
            "database": "unavailable"
        }), 503


# --------------------------------------------------
# 6. CREATE a task
# --------------------------------------------------

@app.post("/api/tasks")
def create_task():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Request body must be a JSON object."
        }), 400

    title = data.get("title")

    if not isinstance(title, str) or not title.strip():
        return jsonify({
            "error": "Task title is required."
        }), 400

    description = data.get("description")

    if description is not None and not isinstance(description, str):
        return jsonify({
            "error": "Description must be a string."
        }), 400

    status = data.get("status", "pending")

    if not isinstance(status, str):
        return jsonify({
            "error": "Status must be a string."
        }), 400

    status = status.strip().lower()

    if status not in ALLOWED_STATUSES:
        return jsonify({
            "error": "Invalid status.",
            "allowed_statuses": sorted(ALLOWED_STATUSES)
        }), 400

    task = Task(
        title=title.strip(),
        description=description,
        status=status
    )

    db.session.add(task)

    try:
        db.session.commit()

    except Exception:
        db.session.rollback()
        app.logger.exception("Failed to create task")

        return jsonify({
            "error": "Could not save the task."
        }), 500

    return jsonify({
        "message": "Task created successfully",
        "task": task.to_dict()
    }), 201


# --------------------------------------------------
# 7. READ all tasks
# --------------------------------------------------

@app.get("/api/tasks")
def get_tasks():

    tasks = db.session.execute(
        db.select(Task).order_by(Task.id.asc())
    ).scalars().all()

    return jsonify({
        "total": len(tasks),
        "tasks": [
            task.to_dict() for task in tasks
        ]
    }), 200


# --------------------------------------------------
# 8. READ a specific task
# --------------------------------------------------

@app.get("/api/tasks/<int:task_id>")
def get_task(task_id):

    task = db.session.get(Task, task_id)

    if task is None:
        return jsonify({
            "error": "Task not found."
        }), 404

    return jsonify({
        "task": task.to_dict()
    }), 200


# --------------------------------------------------
# 9. UPDATE task status
# --------------------------------------------------

@app.patch("/api/tasks/<int:task_id>")
def update_task(task_id):

    task = db.session.get(Task, task_id)

    if task is None:
        return jsonify({
            "error": "Task not found."
        }), 404

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Request body must be a JSON object."
        }), 400

    status = data.get("status")

    if not isinstance(status, str):
        return jsonify({
            "error": "Status is required."
        }), 400

    status = status.strip().lower()

    if status not in ALLOWED_STATUSES:
        return jsonify({
            "error": "Invalid status.",
            "allowed_statuses": sorted(ALLOWED_STATUSES)
        }), 400

    task.status = status

    try:
        db.session.commit()

    except Exception:
        db.session.rollback()
        app.logger.exception("Failed to update task")

        return jsonify({
            "error": "Could not update the task."
        }), 500

    return jsonify({
        "message": "Task updated successfully",
        "task": task.to_dict()
    }), 200


# --------------------------------------------------
# 10. DELETE a task
# --------------------------------------------------

@app.delete("/api/tasks/<int:task_id>")
def delete_task(task_id):

    task = db.session.get(Task, task_id)

    if task is None:
        return jsonify({
            "error": "Task not found."
        }), 404

    db.session.delete(task)

    try:
        db.session.commit()

    except Exception:
        db.session.rollback()
        app.logger.exception("Failed to delete task")

        return jsonify({
            "error": "Could not delete the task."
        }), 500

    return jsonify({
        "message": "Task deleted successfully",
        "task_id": task_id
    }), 200