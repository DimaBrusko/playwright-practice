from playwright.sync_api import Page


class FlashMessage:
    """Всплывающее сообщение #flash из общего макета сайта.

    Это компонент, а не страница: сообщение бывает на многих страницах.
    Поэтому страницы включают его композицией (self.flash = FlashMessage(page)),
    а не наследуются от него: страница «имеет» сообщение, а не «является» им.
    """

    def __init__(self, page: Page) -> None:
        self.root = page.locator("#flash")
        self.close_button = self.root.get_by_role("link", name="Close")

    def close(self) -> None:
        self.close_button.click()
