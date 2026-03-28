FROM python:3.12-slim
WORKDIR /app
COPY shared/ /app/shared/
COPY blog_service/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY blog_service/ /app/
ENV PYTHONPATH=/app
EXPOSE 5005
CMD ["gunicorn", "--bind", "0.0.0.0:5005", "--workers", "2", "--timeout", "60", "run:app"]
