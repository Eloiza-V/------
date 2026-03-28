FROM python:3.12-slim
WORKDIR /app
COPY shared/ /app/shared/
COPY ad_service/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY ad_service/ /app/
ENV PYTHONPATH=/app
EXPOSE 5006
CMD ["gunicorn", "--bind", "0.0.0.0:5006", "--workers", "2", "--timeout", "60", "run:app"]
