FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies including PostgreSQL client and bash
RUN apt-get update && apt-get install -y \
    bash \
    gcc \
    libpq-dev \
    curl \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Copy scripts and make them executable
COPY scripts/ /scripts/
RUN chmod +x /scripts/*.sh

# Create non-root user
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app /scripts
USER appuser

# Expose port
EXPOSE 8000

# Health check with longer start period for migrations
HEALTHCHECK --interval=30s --timeout=30s --start-period=60s --retries=3 \
  CMD curl -f http://localhost:8000/api/v1/health || exit 1

# Use entrypoint script
ENTRYPOINT ["/scripts/entrypoint.sh"]