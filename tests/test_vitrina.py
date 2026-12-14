"""Тесты витрины кофейни «Перемена» на Flask.

Запуск из папки web_cafe: python -m pytest tests/test_vitrina.py -v
"""
import sys
from pathlib import Path

import pytest

# Витрина лежит в соседней папке vitrina/, добавляем её в sys.path.
VITRINA_DIR = Path(__file__).resolve().parent.parent / "vitrina"
sys.path.insert(0, str(VITRINA_DIR))

from app import app, DRINKS  # noqa: E402


@pytest.fixture()
def client():
    """Тестовый клиент Flask с включённым сбором ошибек."""
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_menu_shows_both_drinks(client):
    """На главной есть карточки обоих напитков с ценами и объёмами."""
    response = client.get("/")
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert "Капучино" in html
    assert "Какао" in html
    assert "180" in html and "150" in html
    assert "250 мл" in html and "300 мл" in html


def test_menu_has_links_to_details(client):
    """Названия напитков — ссылки на карточки (требование витрины)."""
    response = client.get("/")
    html = response.get_data(as_text=True)
    assert 'href="/drinks/cappuccino"' in html
    assert 'href="/drinks/cocoa"' in html


def test_cappuccino_card(client):
    """Карточка капучино: описание, объём 250 мл, цена 180 ₽."""
    response = client.get("/drinks/cappuccino")
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert "Капучино" in html
    assert "Эспрессо со взбитым молоком" in html
    assert "250 мл" in html
    assert "180 ₽" in html
    # Ссылка возврата в меню — требование урока.
    assert "Вернуться в меню" in html


def test_cocoa_card(client):
    """Карточка какао: описание, объём 300 мл, цена 150 ₽."""
    response = client.get("/drinks/cocoa")
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert "Какао" in html
    assert "300 мл" in html
    assert "150 ₽" in html


def test_unknown_drink_returns_404_page(client):
    """Несуществующий напиток — страница 404 с возвратом в меню."""
    response = client.get("/drinks/unknown")
    assert response.status_code == 404
    html = response.get_data(as_text=True)
    assert "404" in html
    assert "Вернуться в меню" in html


def test_drinks_prices_match_dictionary():
    """Цены в словаре DRINKS — из условия: капучино 180, какао 150."""
    assert DRINKS["cappuccino"]["price"] == 180
    assert DRINKS["cocoa"]["price"] == 150


def test_stylesheet_served(client):
    """Статика доступна: /static/style.css отвечает 200."""
    response = client.get("/static/style.css")
    assert response.status_code == 200
    assert b"cards" in response.data
