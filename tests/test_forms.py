"""Формы и элементы: заполнение и отправка, ошибки валидации, таблицы, клавиатура."""
import pytest
from playwright.sync_api import Page, expect

from pages.signup_page import SignupPage

VALID_EMAIL = "learner@example.com"
VALID_PASSWORD = "secret123"


@pytest.fixture
def signup_page(page: Page) -> SignupPage:
    """Фикстура нужна только этому модулю, поэтому она здесь, а не в conftest.py."""
    return SignupPage(page).open()


def test_valid_form_creates_account(signup_page: SignupPage) -> None:
    signup_page.fill_form("learner", VALID_EMAIL, VALID_PASSWORD)
    signup_page.field("age").fill("30")
    signup_page.submit()

    expect(signup_page.result).to_have_text("Account created for learner")


def test_browser_blocks_empty_form(signup_page: SignupPage) -> None:
    signup_page.submit()

    # Обязательных полей четыре: username, email, password и чекбокс условий
    expect(signup_page.page.locator("#signup input:invalid")).to_have_count(4)
    # Форма не ушла на сервер: обработчик отправки не успел написать "Checking..."
    expect(signup_page.result).to_be_empty()


@pytest.mark.parametrize(
    ("field", "value", "problem"),
    [
        ("username", "Ab1", "patternMismatch"),
        ("email", "not-an-email", "typeMismatch"),
        ("age", "17", "rangeUnderflow"),
        ("age", "121", "rangeOverflow"),
        ("website", "example.com", "typeMismatch"),
    ],
    ids=["username-uppercase", "email-format", "age-too-small", "age-too-big", "website-no-scheme"],
)
def test_browser_rejects_invalid_value(signup_page: SignupPage, field: str, value: str, problem: str) -> None:
    signup_page.fill_form("learner", VALID_EMAIL, VALID_PASSWORD)
    signup_page.field(field).fill(value)
    signup_page.submit()

    # validity — стандартный объект браузера с флагами нарушений; читаем его через JavaScript
    assert signup_page.field(field).evaluate(f"input => input.validity.{problem}")
    expect(signup_page.result).to_be_empty()


@pytest.mark.parametrize("username", ["tomsmith", "admin"])
def test_server_rejects_taken_username(signup_page: SignupPage, username: str) -> None:
    signup_page.fill_form(username, VALID_EMAIL, VALID_PASSWORD)
    signup_page.submit()

    expect(signup_page.result).to_have_text("Please fix the errors below")
    expect(signup_page.error_for("username")).to_have_text("Username is already taken")
    expect(signup_page.field("username")).to_have_attribute("aria-invalid", "true")


def test_table_sorts_by_column(page: Page) -> None:
    page.goto("/tables")
    table = page.locator("#table1")
    last_names = table.locator("tbody tr td:nth-child(1)")

    table.get_by_role("columnheader", name="Last Name").click()
    # Для списка элементов to_have_text сверяет тексты всех элементов по порядку
    expect(last_names).to_have_text(["Bach", "Conway", "Doe", "Smith"])

    table.get_by_role("columnheader", name="Last Name").click()
    expect(last_names).to_have_text(["Smith", "Doe", "Conway", "Bach"])


def test_find_table_row_by_text(page: Page) -> None:
    page.goto("/tables")

    row = page.locator("#table2 tbody tr").filter(has_text="Conway")

    expect(row.locator(".email")).to_have_text("tconway@earthlink.net")
    expect(row.locator(".dues")).to_have_text("$50.00")


@pytest.mark.parametrize(("key", "shown"), [("Escape", "ESCAPE"), ("Tab", "TAB"), ("a", "A")])
def test_key_press_is_reported(page: Page, key: str, shown: str) -> None:
    page.goto("/key_presses")

    # Клавиша уходит в страницу целиком. Enter в поле #target не берём:
    # в форме из одного поля он отправляет форму и перезагружает страницу.
    page.keyboard.press(key)

    expect(page.locator("#result")).to_have_text(f"You entered: {shown}")
