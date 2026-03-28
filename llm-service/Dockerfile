FROM python:3.12-slim
WORKDIR /app
COPY shared/ /app/shared/
COPY llm-service/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY llm-service/ /app/
ENV PYTHONPATH=/app
EXPOSE 5008
CMD ["gunicorn", "--bind", "0.0.0.0:5008", "--workers", "2", "--timeout", "60", "run:app"]
