from typing import Self

from playwright.sync_api import Page

from pages.components.flash_message import FlashMessage


class BasePage:
    """Общее для всех страниц сайта: объект Page, адрес страницы и общие компоненты.

    Наследник задаёт PATH и свои локаторы. Обёрток вроде click(locator) или
    fill(locator, text) здесь нет намеренно: Playwright сам ждёт элементы,
    а такие обёртки только прячут его API и ничего не добавляют.
    """

    PATH = "/"

    def __init__(self, page: Page) -> None:
        self.page = page
        self.flash = FlashMessage(page)

    def open(self) -> Self:
        """Открывает страницу и возвращает self, чтобы можно было писать цепочкой:
        LoginPage(page).open().login(...). Адрес относительный: base_url задан в pytest.ini.
        """
        self.page.goto(self.PATH)
        return self
