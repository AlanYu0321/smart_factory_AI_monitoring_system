FROM python:3.12-slim

WORKDIR /app
COPY backend/pyproject.toml /app/backend/pyproject.toml
COPY backend/src /app/backend/src
ENV PYTHONPATH=/app/backend/src
EXPOSE 8000
CMD ["python", "-m", "main"]
