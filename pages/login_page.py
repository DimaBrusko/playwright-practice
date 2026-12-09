from playwright.sync_api import Page

from data.users import User
from pages.base_page import BasePage
from pages.dashboard_page import DashboardPage


class LoginPage(BasePage):
    """Страница входа /login (пример Form Authentication)."""

    PATH = "/login"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.heading = page.get_by_role("heading", name="Login Page")
        self.username_input = page.get_by_label("Username")
        self.password_input = page.get_by_label("Password")
        self.login_button = page.get_by_role("button", name="Login")

    def login(self, username: str, password: str) -> None:
        """Заполняет форму и отправляет её. Чем закончилась попытка, проверяет тест."""
        self.username_input.fill(username)
        self.password_input.fill(password)
        self.login_button.click()

    def login_as(self, user: User) -> DashboardPage:
        """Успешный вход: возвращает объект страницы, на которую попадает пользователь."""
        self.login(user.username, user.password)
        return DashboardPage(self.page)
