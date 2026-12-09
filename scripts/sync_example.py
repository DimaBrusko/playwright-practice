"""Первый скрипт: Playwright без pytest. Вся цепочка Browser → BrowserContext → Page — вручную.

Запуск из корня проекта: python scripts/sync_example.py
"""
from playwright.sync_api import sync_playwright

BASE_URL = "https://the-internet.herokuapp.com"


def main() -> None:
    # sync_playwright() запускает драйвер Playwright и закрывает его при выходе из with
    with sync_playwright() as p:
        # Browser — процесс браузера. headless=False: окно видно; slow_mo: пауза перед каждым действием, мс
        browser = p.chromium.launch(headless=False, slow_mo=500)
        # BrowserContext — изолированный «профиль»: свои cookies, localStorage, кэш
        context = browser.new_context(base_url=BASE_URL)
        # Page — вкладка внутри контекста
        page = context.new_page()

        page.goto("/login")
        page.get_by_label("Username").fill("tomsmith")
        page.get_by_label("Password").fill("SuperSecretPassword!")
        page.get_by_role("button", name="Login").click()

        print("Адрес:", page.url)
        print("Заголовок:", page.get_by_role("heading", level=2).inner_text())
        page.screenshot(path="secure-area.png")
        print("Скриншот сохранён в secure-area.png")

        context.close()
        browser.close()


if __name__ == "__main__":
    main()
