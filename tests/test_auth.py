"""Авторизация: вход и выход, cookies, localStorage, сохранение сессии (storage_state)."""
from collections.abc import Callable

import pytest
from playwright.sync_api import BrowserContext, Page, expect

from data.users import VALID_USER
from pages.dashboard_page import DashboardPage
from pages.login_page import LoginPage


def test_successful_login(login_page: LoginPage, base_url: str) -> None:
    dashboard = login_page.login_as(VALID_USER)

    expect(dashboard.page).to_have_url(base_url + DashboardPage.PATH)
    expect(dashboard.heading).to_be_visible()
    expect(dashboard.flash.root).to_contain_text("You logged into a secure area!")
    expect(dashboard.username).to_have_text(VALID_USER.username)


@pytest.mark.parametrize(
    ("username", "password", "message"),
    [
        # В имени пробел: такого пользователя нельзя создать через API сайта,
        # значит, он гарантированно не существует.
        ("no such user", VALID_USER.password, "Your username is invalid!"),
        (VALID_USER.username, "wrong-password", "Your password is invalid!"),
        ("", "", "Your username is invalid!"),
    ],
    ids=["unknown-username", "wrong-password", "empty-form"],
)
def test_login_with_invalid_credentials(
    login_page: LoginPage, username: str, password: str, message: str
) -> None:
    login_page.login(username, password)

    expect(login_page.flash.root).to_contain_text(message)
    expect(login_page.heading).to_be_visible()


def test_flash_message_can_be_closed(login_page: LoginPage) -> None:
    login_page.login("", "")
    expect(login_page.flash.root).to_be_visible()

    login_page.flash.close()

    expect(login_page.flash.root).to_be_hidden()


def test_logout(login_page: LoginPage, base_url: str) -> None:
    dashboard = login_page.login_as(VALID_USER)

    dashboard.logout()

    # Тот же объект login_page снова пригоден: локаторы ищут элементы заново при каждом обращении
    expect(login_page.page).to_have_url(base_url + LoginPage.PATH)
    expect(login_page.flash.root).to_contain_text("You logged out of the secure area!")


def test_secure_area_requires_login(page: Page, base_url: str) -> None:
    DashboardPage(page).open()

    expect(page).to_have_url(base_url + LoginPage.PATH)
    expect(LoginPage(page).flash.root).to_contain_text("You must login to view the secure area!")


def test_session_cookie_is_http_only(login_page: LoginPage, context: BrowserContext) -> None:
    login_page.login_as(VALID_USER)

    session_cookie = next(c for c in context.cookies() if c["name"] == "rack.session")

    # httpOnly: cookie не видна JavaScript на странице, её не украсть через XSS
    assert session_cookie["httpOnly"] is True
    assert "rack.session" not in login_page.page.evaluate("document.cookie")


def test_clearing_cookies_logs_user_out(login_page: LoginPage, context: BrowserContext, base_url: str) -> None:
    dashboard = login_page.login_as(VALID_USER)

    context.clear_cookies()
    dashboard.page.reload()

    expect(dashboard.page).to_have_url(base_url + LoginPage.PATH)


def test_cookies_move_session_to_another_context(
    login_page: LoginPage, context: BrowserContext, new_context: Callable[..., BrowserContext]
) -> None:
    login_page.login_as(VALID_USER)

    # Второй контекст — как другой браузер: своих cookies у него нет
    other_context = new_context()
    other_context.add_cookies(context.cookies())
    dashboard = DashboardPage(other_context.new_page()).open()

    expect(dashboard.heading).to_be_visible()


def test_saved_session_opens_secure_area_without_login(logged_in_page: Page) -> None:
    dashboard = DashboardPage(logged_in_page).open()

    expect(dashboard.heading).to_be_visible()
    expect(dashboard.username).to_have_text(VALID_USER.username)


def test_storage_state_keeps_local_storage(page: Page, new_context: Callable[..., BrowserContext]) -> None:
    page.goto("/")
    page.evaluate("localStorage.setItem('theme', 'dark')")

    state = page.context.storage_state()  # без path — вернёт словарь
    restored_page = new_context(storage_state=state).new_page()
    restored_page.goto("/")

    assert restored_page.evaluate("localStorage.getItem('theme')") == "dark"


def test_login_through_api_is_shared_with_browser(page: Page) -> None:
    # page.request делит cookies с контекстом браузера: вход через API без формы
    response = page.request.post(
        "/api/sessions", data={"username": VALID_USER.username, "password": VALID_USER.password}
    )
    expect(response).to_be_ok()

    dashboard = DashboardPage(page).open()

    expect(dashboard.heading).to_be_visible()
