FROM python:3.12-slim
WORKDIR /app
COPY shared/ /app/shared/
COPY drug-service/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY drug-service/ /app/
ENV PYTHONPATH=/app
EXPOSE 5002
CMD ["gunicorn", "--bind", "0.0.0.0:5002", "--workers", "2", "--timeout", "60", "run:app"]
