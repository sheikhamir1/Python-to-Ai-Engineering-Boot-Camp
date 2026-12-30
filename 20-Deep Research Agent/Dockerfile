# =============================================================================
# Deep Research Agent - Dockerfile
# =============================================================================
# Builds a containerized version of the Deep Research Agent.
# Includes Python 3.11, all dependencies, and the source code.
#
# Usage:
#   docker build -t autonomuisdeep-research-agent .
#   docker run -it --env-file .env autonomuisdeep-research-agent
#   docker run -it --env-file .env autonomuisdeep-research-agent python main.py
# =============================================================================

FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install minimal system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better layer caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application
COPY . .

# Create directories for runtime data
RUN mkdir -p checkpoints logs output

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Default command: run the CLI
CMD ["python", "main.py"]