# Витрина кофейни на Flask.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Сначала только зависимости — слой кэшируется.
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt

# Затем код витрины: app.py, templates/, static/.
COPY . .

# Внутри контейнера витрина занимает порт 8000.
EXPOSE 8000

# Flask запускается через встроенный сервер разработки,
# как в уроке (python -m flask --app app run) с нужным адресом.
CMD ["python", "-m", "flask", "--app", "app", "run", "--host=0.0.0.0", "--port=8000"]
