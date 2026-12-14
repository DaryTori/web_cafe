# Калькулятор заказа на FastAPI.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Сначала только зависимости — слой кэшируется.
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt

# Затем код калькулятора: main.py и index.html.
COPY . .

# Внутри контейнера калькулятор занимает порт 8000.
EXPOSE 8000

# Uvicorn запускает приложение main:app, как в уроке,
# но без --reload (в контейнере перезагрузка не нужна).
CMD ["python", "-m", "uvicorn", "main:app", "--host=0.0.0.0", "--port=8000"]
