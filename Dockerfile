# Use an official Python image
FROM python:3.12-slim

# Python environment configuration
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Set the working directory
WORKDIR /app

# Create a non-root application user
RUN addgroup --system app && adduser --system --ingroup app app

# Copy dependency list
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY --chown=app:app . .

# Run as a non-root user
USER app

# Application port
EXPOSE 5000

# Start the application using Gunicorn
CMD ["gunicorn", "--bind=0.0.0.0:5000", "--workers=1", "--access-logfile=-", "--error-logfile=-", "app:app"]
