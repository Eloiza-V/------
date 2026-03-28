FROM python:3.12-slim
WORKDIR /app
COPY shared/ /app/shared/
COPY price-service/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY price-service/ /app/
ENV PYTHONPATH=/app
CMD ["python", "worker.py"]
