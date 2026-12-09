"""Задание 3. Ожидания. Теория: docs/03_waits.md, примеры: tests/test_waits.py

Страница /dynamic_controls. Каждое действие на ней длится около трёх секунд,
и всё это время кнопка недоступна.
Нельзя: time.sleep() и page.wait_for_timeout(). Ждите состояния страницы через expect().

Запуск: pytest exercises/test_ex03_waits.py
"""
import pytest
from playwright.sync_api import Page, expect  # noqa: F401


def test_checkbox_can_be_removed_and_added_back(page: Page) -> None:
    """1. Нажмите Remove. Дождитесь сообщения "It's gone!" и проверьте, что чекбокса больше нет.
    2. Нажмите Add. Дождитесь "It's back!" и проверьте, что чекбокс снова на странице.

    Вопрос: после первого нажатия кнопка меняет текст с Remove на Add.
    Почему click() по кнопке Add не падает, хотя такой кнопки сразу после нажатия ещё нет?
    """
    pytest.fail("Задание 3.1 не выполнено")


def test_input_can_be_enabled_and_disabled(page: Page) -> None:
    """1. Проверьте, что поле ввода сейчас недоступно.
    2. Нажмите Enable, дождитесь "It's enabled!", введите текст и проверьте значение поля.
    3. Нажмите Disable и проверьте, что поле снова недоступно.
    """
    pytest.fail("Задание 3.2 не выполнено")
