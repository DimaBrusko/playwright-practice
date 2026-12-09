"""Ожидания: автоожидание действий, проверки expect() с повтором, таймауты и ошибки по ним.

Здесь нет ни одного time.sleep(): тесты ждут состояния страницы, а не секунды.
"""
import pytest
from playwright.sync_api import Page, expect
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError


@pytest.mark.slow
@pytest.mark.parametrize("example", [1, 2], ids=["hidden-element", "element-added-later"])
def test_text_appears_after_loading(page: Page, example: int) -> None:
    page.goto(f"/dynamic_loading/{example}")
    page.get_by_role("button", name="Start").click()

    # Загрузка идёт 5 секунд, а expect по умолчанию ждёт тоже 5: даём запас.
    expect(page.get_by_role("heading", name="Hello World!")).to_be_visible(timeout=10_000)
    expect(page.locator("#loading")).to_be_hidden()


@pytest.mark.slow
def test_slow_api_answer_is_awaited(page: Page) -> None:
    page.goto("/slow_api")
    page.get_by_label("Delay before each answer").fill("3000")
    call_button = page.get_by_role("button", name="Call the API")
    status = page.get_by_role("status")

    call_button.click()

    expect(status).to_have_text("Loading (attempt 1)...")
    expect(call_button).to_be_disabled()
    expect(status).to_have_text("Data loaded on attempt 1", timeout=10_000)
    expect(call_button).to_be_enabled()


def test_page_retries_until_api_succeeds(page: Page) -> None:
    page.goto("/slow_api")
    page.get_by_label("Delay before each answer").fill("0")
    page.get_by_label("How many attempts fail").fill("2")

    page.get_by_role("button", name="Call the API").click()

    # Между попытками страница ждёт по секунде, плюс время ответа сервера
    expect(page.get_by_role("status")).to_have_text("Data loaded on attempt 3", timeout=10_000)
    expect(page.locator("#attempts li")).to_have_text([
        "500: Attempt 1 failed with 500",
        "500: Attempt 2 failed with 500",
        "200: Data loaded on attempt 3",
    ])


def test_errors_when_element_never_appears(page: Page) -> None:
    page.goto("/dynamic_loading/1")
    # Кнопку Start не нажимаем, поэтому скрытый текст так и не покажется
    hidden_text = page.get_by_role("heading", name="Hello World!")

    # Действие (click, fill ...) не дождалось элемента: TimeoutError
    with pytest.raises(PlaywrightTimeoutError):
        hidden_text.click(timeout=1_000)

    # Проверка expect не дождалась нужного состояния: AssertionError
    with pytest.raises(AssertionError):
        expect(hidden_text).to_be_visible(timeout=1_000)
