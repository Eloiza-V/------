FROM python:3.12-slim
WORKDIR /app
COPY shared/ /app/shared/
COPY miniodb-service/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY miniodb-service/ /app/
ENV PYTHONPATH=/app
EXPOSE 5007
CMD ["gunicorn", "--bind", "0.0.0.0:5007", "--workers", "2", "--timeout", "60", "run:app"]
