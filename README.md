# Кофейня «Перемена» (web_cafe)

Учебный проект главы 2 курса
[«Веб-разработка на Python»](https://практика.ркси.рф/) (РКЭИ, преподаватель Каламбет В.Б.):
сайт кофейни из двух приложений — **витрина на Flask** и **калькулятор заказа на FastAPI**.

- Витрина: меню с карточками «Капучино» (180 ₽, 250 мл) и «Какао» (150 ₽, 300 мл);
  названия ведут на карточки с описанием, объёмом и ценой; несуществующий напиток — 404.
- Калькулятор: форма выбора напитка, числа чашек (1–10) и овсяного молока (+30 ₽ за чашку);
  расчёт возвращает JSON `{"drink", "quantity", "unit_price", "total"}`.
- Пример заказа из урока: **два капучино = 360 ₽ на обычном молоке и 420 ₽ на овсяном**
  (`(180 + 30) × 2 = 420 ₽`).
- Оба приложения запускаются по отдельности или вместе через Docker Compose
  (у каждого свой порт: витрина — PORT1, калькулятор — PORT2).

## Структура проекта

```
web_cafe/
├── compose.yaml            ← запуск обоих приложений (PORT1, PORT2, BIND_IP)
├── .gitignore
├── .env                    ← порты для локального запуска (уже настроены)
├── .env.example            ← шаблон для учебного сервера
├── README.md
├── vitrina/                ← витрина на Flask
│   ├── app.py              ← маршруты /, /drinks/<slug>, обработчик 404
│   ├── requirements.txt    ← Flask
│   ├── Dockerfile
│   ├── .dockerignore
│   ├── templates/          ← base.html, menu.html, drink.html, 404.html
│   └── static/style.css
└── kalkulyator/            ← калькулятор на FastAPI
    ├── main.py             ← GET / (форма) и GET /api/price (расчёт)
    ├── index.html          ← форма заказа
    ├── requirements.txt    ← fastapi, fastapi-offline, uvicorn
    ├── Dockerfile
    └── .dockerignore
```

## Запуск по отдельности (как в уроках)

Общее виртуальное окружение создаётся один раз в папке `web_cafe`:

```bash
cd ~/Документы/ivanov/web_cafe      # ваша фамилия вместо ivanov
python3.12 -m venv .venv
source .venv/bin/activate
```

Витрина (порт 5000):

```bash
cd vitrina
python -m pip install -r requirements.txt
python -m flask --app app run --port 5000
```

Открыть http://127.0.0.1:5000/ — меню; карточки: /drinks/cappuccino, /drinks/cocoa.

Калькулятор (порт 8000):

```bash
cd ../kalkulyator
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload
```

Открыть http://127.0.0.1:8000/ — форма; документация API: http://127.0.0.1:8000/docs.

Проверка заказа из урока: два капучино с овсяным молоком → **420 ₽**.
Прямой запрос: http://127.0.0.1:8000/api/price?drink=cappuccino&quantity=2&oat=true
→ `{"drink":"cappuccino","quantity":2,"unit_price":210,"total":420}`.

## Запуск вместе через Docker Compose

Требуется Docker. В папке с compose.yaml:

```bash
docker compose up -d --build
docker compose ps
```

- Витрина: http://127.0.0.1:5000/ (PORT1=5000)
- Калькулятор: http://127.0.0.1:8000/ (PORT2=8000), /docs — документация API

Журналы: `docker compose logs --tail=30 vitrina` (или `kalkulyator`).
Остановка: `docker compose down`.

## Развёртывание на учебном сервере

1. На учебном компьютере: создайте публичный репозиторий GitHub `web_cafe`,
   скопируйте в него файлы проекта (`git init` → `git add .` → `git commit`
   → `git push`; `.venv/` и `.env` в репозиторий не попадут — они в `.gitignore`).
2. На сервере (SSH): `newproject ivanov-web-cafe`, затем в выданном каталоге
   `git pull` вашего репозитория.
3. Отредактируйте серверный `.env` под выданный диапазон портов, например:
   ```
   PORT1=20010
   PORT2=20011
   BIND_IP=0.0.0.0
   ```
4. `docker compose up -d --build` — и откройте с компьютера в кабинете:
   витрину `http://192.168.1.11:20010/`, калькулятор `http://192.168.1.11:20011/`
   (адрес сервера и порты подставьте свои).

## Автотесты

В проекте есть проверочные тесты (pytest). Из папки `web_cafe`
при активированном окружении:

```bash
python -m pip install pytest httpx
python -m pytest tests/ -v
```

Тесты проверяют: обе карточки и цены на витрине, страницу 404, все сценарии
урока калькулятора (150, 360, 420, 1800 ₽), границы количества (0, 11, abc → 422)
и недопустимый напиток (`tea` → 422).

## Ссылки для сдачи

- Репозиторий: https://github.com/<ваш-логин>/web_cafe
- Витрина: http://<IP-сервера>:<PORT1>/
- Калькулятор: http://<IP-сервера>:<PORT2>/ (документация: /docs)
