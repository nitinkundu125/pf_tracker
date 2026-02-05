# Stage 1: Build Frontend
FROM node:18-alpine as frontend-builder
WORKDIR /app/frontend
COPY frontend/package*.json ./
RUN npm install
COPY frontend/ ./
RUN npm run build

# Stage 2: Build Backend & Serve
FROM python:3.11-slim
WORKDIR /app

# Install system dependencies (if any)
RUN apt-get update && apt-get install -y --no-install-recommends gcc python3-dev \
    && rm -rf /var/lib/apt/lists/*

# Install python dependencies
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy Backend Code
COPY backend/app ./app
COPY backend/alembic.ini .
COPY backend/alembic ./alembic

# Copy Built Frontend to 'static'
COPY --from=frontend-builder /app/frontend/dist ./static

# Set Env
ENV PYTHONUNBUFFERED=1
ENV PORT=8000

# Run
# Note: We need to run migrations on startup? 
# Ideally, migration command should be part of release phase or startup script.
# For simplicity, we can try running it here, but typically better to separate.
# We'll use a startup script.
CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port $PORT"]
