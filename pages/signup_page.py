from playwright.sync_api import Locator, Page

from pages.base_page import BasePage


class SignupPage(BasePage):
    """Форма регистрации на /form_validation.

    Сначала поля проверяет браузер (HTML5: required, pattern, min/max, type="email").
    Если браузер пропустил форму, её проверяет сервер и пишет ошибки под полями.
    """

    PATH = "/form_validation"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.terms_checkbox = page.get_by_label("I accept the terms")
        self.submit_button = page.get_by_role("button", name="Create account")
        # Итог отправки: <p id="result" role="status">
        self.result = page.get_by_role("status")

    def field(self, name: str) -> Locator:
        """Поле формы по имени: username, email, age, website, password.

        id полей совпадают с их именами, поэтому один метод заменяет пять атрибутов.
        """
        return self.page.locator(f"#{name}")

    def error_for(self, name: str) -> Locator:
        """Ошибка сервера под полем (span#<name>-error)."""
        return self.page.locator(f"#{name}-error")

    def fill_form(self, username: str, email: str, password: str, accept_terms: bool = True) -> None:
        """Заполняет обязательные поля. Необязательные (age, website) тест заполняет сам."""
        self.field("username").fill(username)
        self.field("email").fill(email)
        self.field("password").fill(password)
        self.terms_checkbox.set_checked(accept_terms)

    def submit(self) -> None:
        self.submit_button.click()
