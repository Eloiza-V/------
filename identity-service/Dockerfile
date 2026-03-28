FROM python:3.12-slim

WORKDIR /app

# Сначала копируем общий пакет
COPY shared/ /app/shared/

# Затем сервис
COPY identity-service/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY identity-service/ /app/

ENV PYTHONPATH=/app

EXPOSE 5001

CMD ["gunicorn", "--bind", "0.0.0.0:5001", "--workers", "2", "--timeout", "60", "run:app"]
