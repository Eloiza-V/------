FROM python:3.12-slim
WORKDIR /app
COPY shared/ /app/shared/
COPY organization-service/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY organization-service/ /app/
ENV PYTHONPATH=/app
EXPOSE 5003
CMD ["gunicorn", "--bind", "0.0.0.0:5003", "--workers", "2", "--timeout", "60", "run:app"]
