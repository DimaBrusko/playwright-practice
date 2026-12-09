"""Тот же Playwright через async API. Он нужен, когда много дел идёт одновременно:
здесь три страницы открываются параллельно в одном браузере, каждая в своём контексте.

Запуск из корня проекта: python scripts/async_example.py
"""
import asyncio
import time

from playwright.async_api import Browser, async_playwright

BASE_URL = "https://the-internet.herokuapp.com"
PATHS = ["/checkboxes", "/dropdown", "/tables"]


async def read_heading(browser: Browser, path: str) -> str:
    context = await browser.new_context(base_url=BASE_URL)
    page = await context.new_page()
    await page.goto(path)
    heading = await page.locator("h3").first.inner_text()
    await context.close()
    return f"{path}: {heading}"


async def main() -> None:
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        started = time.perf_counter()

        # gather запускает корутины одновременно и ждёт, пока завершатся все
        results = await asyncio.gather(*(read_heading(browser, path) for path in PATHS))

        print("\n".join(results))
        print(f"Три страницы за {time.perf_counter() - started:.1f} с")
        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
