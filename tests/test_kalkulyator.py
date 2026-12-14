"""Тесты калькулятора заказа на FastAPI.

Запуск из папки web_cafe: python -m pytest tests/test_kalkulyator.py -v
"""
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

# Калькулятор лежит в соседней папке kalkulyator/.
KALK_DIR = Path(__file__).resolve().parent.parent / "kalkulyator"
sys.path.insert(0, str(KALK_DIR))

from main import app  # noqa: E402

client = TestClient(app)


def api(drink, quantity, oat=None):
    """Прямой запрос к /api/price, как в уроке (шаг 5)."""
    params = f"drink={drink}&quantity={quantity}"
    if oat is not None:
        params += f"&oat={str(oat).lower()}"
    return client.get(f"/api/price?{params}")


def test_home_serves_form():
    """Корневой маршрут отдаёт HTML-форму калькулятора."""
    response = client.get("/")
    assert response.status_code == 200
    assert b'form id="order"' in response.content
    assert b"/api/price" in response.content


def test_order_from_lesson_two_cappuccino():
    """Заказ из урока: 2 капучино без молока — 360 ₽."""
    response = api("cappuccino", 2, oat=False)
    assert response.status_code == 200
    assert response.json() == {
        "drink": "cappuccino",
        "quantity": 2,
        "unit_price": 180,
        "total": 360,
    }


def test_order_from_lesson_oat_milk():
    """Заказ из урока: 2 капучино на овсяном — 420 ₽ ((180+30)×2)."""
    response = api("cappuccino", 2, oat=True)
    assert response.status_code == 200
    data = response.json()
    assert data["unit_price"] == 210
    assert data["total"] == 420


def test_one_cocoa():
    """Одна чашка какао — 150 ₽ (таблица проверки из урока)."""
    response = api("cocoa", 1, oat=False)
    assert response.status_code == 200
    assert response.json()["total"] == 150


def test_ten_cocoa_oat_upper_bound():
    """Верхняя граница: 10 какао на овсяном — 1 800 ₽."""
    response = api("cocoa", 10, oat=True)
    assert response.status_code == 200
    data = response.json()
    assert data["unit_price"] == 180
    assert data["total"] == 1800


def test_default_quantity_is_one():
    """Без количества сервер берёт 1 чашку (Query(1, ge=1, le=10))."""
    response = client.get("/api/price?drink=cappuccino")
    assert response.status_code == 200
    assert response.json()["quantity"] == 1
    assert response.json()["total"] == 180


def test_quantity_zero_rejected():
    """quantity=0 — серверная проверка 422 с полем detail."""
    response = api("cappuccino", 0)
    assert response.status_code == 422
    assert "detail" in response.json()


def test_quantity_eleven_rejected():
    """quantity=11 — выше верхней границы, 422."""
    response = api("cappuccino", 11)
    assert response.status_code == 422


def test_quantity_text_rejected():
    """quantity=abc — вместо числа текст, 422."""
    response = client.get("/api/price?drink=cappuccino&quantity=abc")
    assert response.status_code == 422


def test_unknown_drink_rejected():
    """drink=tea — недопустимое значение Literal, 422."""
    response = client.get("/api/price?drink=tea&quantity=1")
    assert response.status_code == 422
    # В ответе названо поле, которое не прошло проверку.
    body = response.json()
    assert any("drink" in str(err["loc"]) for err in body["detail"])


def test_docs_available():
    """Документация API (/docs) открывается — требование урока деплоя."""
    response = client.get("/docs")
    assert response.status_code == 200
