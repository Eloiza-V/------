FROM python:3.12-slim
WORKDIR /app
COPY shared/ /app/shared/
COPY userspace-service/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY userspace-service/ /app/
ENV PYTHONPATH=/app
EXPOSE 5004
CMD ["gunicorn", "--bind", "0.0.0.0:5004", "--workers", "2", "--timeout", "60", "run:app"]
