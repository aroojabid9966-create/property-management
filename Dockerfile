# Use official lightweight Python image
FROM python:3.11-slim as builder

# Set env variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Set work directory
WORKDIR /app

# Install system dependencies required for binary packages
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Upgrade pip and install dependencies
RUN pip install --no-cache-dir --upgrade pip
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt gunicorn

# Final release stage
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Copy installed dependencies from builder stage
COPY --from=builder /usr/local/lib/python3.11/site-packages/ /usr/local/lib/python3.11/site-packages/
COPY --from=builder /usr/local/bin/ /usr/local/bin/

# Copy the rest of the Django project files
COPY . .

# Ensure directories for uploaded media and static files exist
RUN mkdir -p /app/media /app/static

# Create a non-privileged system user for security best practices
RUN useradd -U appuser && chown -R appuser:appuser /app

# Switch to the non-root user
USER appuser

# Expose the application port
EXPOSE 8000

# Run using Gunicorn production WSGI server
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "3", "relasto.wsgi:application"]
