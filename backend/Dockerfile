FROM python:3.12-slim
WORKDIR /app
ENV PYTHONPATH=/app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["sh", "-c", "alembic upgrade head && python -c 'from app.init_db import create_default_admin; create_default_admin()' && uvicorn app.main:app --host 0.0.0.0 --port 8000"]