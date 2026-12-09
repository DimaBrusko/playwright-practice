"""Задание 6. Сеть и события страницы. Теория: docs/05_advanced.md, примеры: tests/test_network.py

Страница /network_console: каждая кнопка заставляет браузер что-то сделать,
а результат дописывается строкой в список #event-log.

Запуск: pytest exercises/test_ex06_network.py
"""
import pytest
from playwright.sync_api import Page, expect  # noqa: F401


def test_failing_request_is_reported(page: Page) -> None:
    """6.1. Нажмите «Request that fails (500)». Поймайте этот ответ через page.expect_response
    и проверьте, что его статус 500. Затем проверьте строку в #event-log:
    "Request failed with status 500".
    """
    pytest.fail("Задание 6.1 не выполнено")


def test_console_messages_are_collected(page: Page) -> None:
    """6.2. Подпишитесь на событие "console" (page.on) до нажатия «Log to the console».
    После нажатия проверьте, что пришли три сообщения страницы с типами log, warning
    и error, а текст сообщения об ошибке — "the-internet: an error message".

    Осторожно, в консоли бывают и чужие сообщения: например, браузер пишет туда
    об ошибках загрузки ресурсов. Отберите только строки, которые начинаются с "the-internet:".
    Подумайте, как убедиться, что все сообщения уже пришли, прежде чем их проверять.
    Подсказка: обработчик передайте через lambda или свою функцию. Встроенный метод
    вроде messages.append Playwright не примет: он помечает обработчик своим атрибутом.
    """
    pytest.fail("Задание 6.2 не выполнено")


def test_fetched_json_can_be_mocked(page: Page) -> None:
    """6.3. Подмените ответ на запрос кнопки «Fetch JSON»: пусть сервер «вернёт»
    {"fruit": "kiwi", "count": 42}. Ожидаемая строка в #event-log:
    'Fetched JSON: {"fruit":"kiwi","count":42}'
    Посчитайте вызовы своего обработчика: он должен сработать ровно один раз.
    """
    pytest.fail("Задание 6.3 не выполнено")


def test_thrown_error_is_caught(page: Page) -> None:
    """6.4 (бонус). Нажмите «Throw a JavaScript error» и поймайте ошибку страницы
    через page.expect_event("pageerror"). В её тексте должно быть "thrown on purpose".
    """
    pytest.fail("Задание 6.4 не выполнено")
