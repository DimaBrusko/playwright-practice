"""Задание 4. Возможности pytest. Теория: docs/04_pytest.md, примеры: conftest.py, tests/test_forms.py

Запуск: pytest exercises/test_ex04_pytest.py -v
"""
import pytest
from playwright.sync_api import Page, expect  # noqa: F401


def test_status_codes(page: Page) -> None:
    """4.1. Параметризация.

    Сделайте тест параметризованным по кодам 200, 301, 404 и 500 и дайте прогонам
    понятные ids. В тесте откройте /status_codes/<код> и проверьте статус ответа:
    page.goto() возвращает объект Response.
    В выводе pytest -v должно быть четыре отдельных теста.
    """
    pytest.fail("Задание 4.1 не выполнено")


def test_page_in_german(page: Page) -> None:
    """4.2. Маркер browser_context_args и своя фикстура.

    1. Напишите в этом файле фикстуру locale_page: открывает /locale и возвращает page.
       Используйте её в этом тесте вместо фикстуры page.
    2. Маркером @pytest.mark.browser_context_args(...) настройте контекст браузера:
       язык locale="de-DE" и часовой пояс timezone_id="Europe/Berlin".
    3. Проверьте на странице:
       #greeting = "Hallo!", #server-language = "de",
       #browser-timezone = "Europe/Berlin", #formatted-number = "1.234.567,891".

    Вопрос: откуда сервер узнал язык, если вы не меняли адрес страницы?
    """
    pytest.fail("Задание 4.2 не выполнено")


# 4.3. Без кода, только команды. Результаты запишите сюда в комментарий.
# - Запустите эталонные тесты последовательно и параллельно: pytest и pytest -n auto.
#   Сравните время.
# - Запустите только быстрые тесты: pytest -m "not slow". Сколько тестов отобрано?
# - Запустите один тест по имени: pytest -k "logout" -v
# - Запустите test_auth.py с видимым браузером и замедлением: pytest tests/test_auth.py --headed --slowmo 300
