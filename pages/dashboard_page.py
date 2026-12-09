from playwright.sync_api import Page

from pages.base_page import BasePage


class DashboardPage(BasePage):
    """Закрытый раздел /secure (Secure Area), куда пользователь попадает после входа.

    В плане обучения это DashboardPage — «главная страница после авторизации».
    """

    PATH = "/secure"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        # exact=True обязателен: по умолчанию имя ищется как подстрока без учёта регистра,
        # и под "Secure Area" попал бы ещё подзаголовок "Welcome to the Secure Area...".
        self.heading = page.get_by_role("heading", name="Secure Area", exact=True)
        self.username = page.locator("#username")
        self.logout_link = page.get_by_role("link", name="Logout")

    def logout(self) -> None:
        """Выходит из аккаунта. Сайт после этого открывает /login.

        LoginPage здесь не возвращаем: login_page.py уже импортирует этот модуль,
        и обратный импорт замкнул бы зависимости в цикл.
        """
        self.logout_link.click()
