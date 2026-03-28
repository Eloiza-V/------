FROM python:3.12-slim

WORKDIR /app

COPY shared/ /app/shared/
COPY postgresdb-service/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY postgresdb-service/ /app/

ENV PYTHONPATH=/app

# Применяет миграции и завершает работу
CMD ["python", "init_db.py"]
