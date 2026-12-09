"""Общие фикстуры проекта.

Фикстуры pytest-playwright (playwright, browser, context, new_context, page, base_url ...)
объявлять не нужно: плагин подключается сам. Здесь только то, чего в нём нет.

Фикстуры — это внедрение зависимостей (Dependency Injection): тест просит объект
по имени аргумента, а как его создать и убрать, решает pytest.
"""
import os
from collections.abc import Callable, Iterator
from pathlib import Path

import pytest
from playwright.sync_api import APIRequestContext, Browser, BrowserContext, Page, Playwright, expect

from data.users import VALID_USER
from pages.login_page import LoginPage

# Адрес API для test_api.py. Переменная окружения нужна, чтобы прогнать тесты
# против другого стенда без правки кода: API_BASE_URL=http://localhost:3000 pytest
API_BASE_URL = os.getenv("API_BASE_URL", "https://jsonplaceholder.typicode.com")


@pytest.fixture
def login_page(page: Page) -> LoginPage:
    """Открытая страница входа: тест сразу получает готовый page object."""
    return LoginPage(page).open()


@pytest.fixture(scope="session")
def auth_state(
    browser: Browser, browser_context_args: dict, tmp_path_factory: pytest.TempPathFactory
) -> Path:
    """Входит через форму один раз за прогон и сохраняет cookies и localStorage в файл.

    scope="session": вход выполняется один раз, а не перед каждым тестом.
    При параллельном запуске (pytest -n 4) у каждого процесса-воркера своя сессия pytest,
    поэтому вход выполнится по разу в каждом воркере.
    """
    context = browser.new_context(**browser_context_args)
    try:
        page = context.new_page()
        dashboard = LoginPage(page).open().login_as(VALID_USER)
        expect(dashboard.heading).to_be_visible()  # сохраняем состояние только после входа
        state_file = tmp_path_factory.mktemp("auth") / "state.json"
        context.storage_state(path=state_file)
    finally:
        context.close()
    return state_file


@pytest.fixture
def logged_in_page(new_context: Callable[..., BrowserContext], auth_state: Path) -> Page:
    """Страница в новом контексте с сохранённой сессией: тест начинается уже залогиненным.

    new_context — фикстура pytest-playwright: создаёт контекст с настройками из
    командной строки (base_url, трейсы, видео) и сама закрывает его после теста.
    """
    return new_context(storage_state=auth_state).new_page()


@pytest.fixture(scope="session")
def api_request(playwright: Playwright) -> Iterator[APIRequestContext]:
    """HTTP-клиент для JSONPlaceholder, один на весь прогон.

    Код после yield — очистка: выполнится после всех тестов, даже если какой-то упал.
    """
    context = playwright.request.new_context(base_url=API_BASE_URL)
    yield context
    context.dispose()
