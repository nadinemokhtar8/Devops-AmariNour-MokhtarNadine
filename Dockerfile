# ─────────────────────────────────────────────
#  Stage 1 – Build / install dependencies
#  Uses pre-downloaded wheels (no internet needed)
# ─────────────────────────────────────────────
FROM python:3.11-slim AS builder

WORKDIR /app

# Copy pre-downloaded wheels and requirements
COPY wheels/ /wheels/
COPY requirements.txt .

# Install from local wheels — no network required
RUN pip install --prefix=/install --no-cache-dir \
    --no-index --find-links=/wheels \
    -r requirements.txt


# ─────────────────────────────────────────────
#  Stage 2 – Runtime image
# ─────────────────────────────────────────────
FROM python:3.11-slim

# Non-root user for security
RUN useradd --create-home appuser
WORKDIR /home/appuser/app

# Ensure data directory exists with correct permissions
RUN mkdir -p /home/appuser/app/data && chown -R appuser:appuser /home/appuser/app

# Copy installed packages from builder stage
COPY --from=builder /install /usr/local

# Copy application source
COPY --chown=appuser:appuser . .

USER appuser

# Expose the application port
EXPOSE 5000

# Environment defaults (overridable via docker run -e or Compose)
ENV FLASK_ENV=production \
    FLASK_DEBUG=0 \
    DATABASE_URL=sqlite:////home/appuser/app/data/incidents.db \
    SECRET_KEY=change-me-in-production

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:5000/health')"

# Run with gunicorn (production WSGI server)
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--timeout", "60", "run:app"]
