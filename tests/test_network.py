"""Сеть: перехват запросов, подмена ответов, ожидание ответов, блокировка ресурсов, ошибки JS."""
import re

from playwright.sync_api import Page, Route, expect

SUGGESTIONS_API = "**/autocomplete/suggestions*"


def test_mocked_suggestions_are_shown(page: Page) -> None:
    # Обработчик регистрируем до действия, которое вызовет запрос
    page.route(SUGGESTIONS_API, lambda route: route.fulfill(json=["Mockberry", "Mockfruit"]))
    page.goto("/autocomplete?delay=0")
    search = page.get_by_role("combobox", name="Fruit")

    search.fill("m")
    expect(page.get_by_role("option")).to_have_text(["Mockberry", "Mockfruit"])

    search.press("ArrowDown")
    search.press("Enter")
    expect(page.locator("#selected")).to_have_text("You selected: Mockberry")


def test_waits_for_real_api_response(page: Page) -> None:
    page.goto("/autocomplete?delay=0")

    with page.expect_response(lambda response: "/autocomplete/suggestions" in response.url) as response_info:
        page.get_by_role("combobox", name="Fruit").fill("ap")
    response = response_info.value

    assert response.ok
    assert response.json() == ["Apple", "Apricot"]
    expect(page.get_by_role("option")).to_have_text(["Apple", "Apricot"])


def test_real_response_is_changed_on_the_fly(page: Page) -> None:
    def add_fruit(route: Route) -> None:
        response = route.fetch()  # настоящий запрос к серверу
        route.fulfill(response=response, json=response.json() + ["Apple pie (added by test)"])

    page.route(SUGGESTIONS_API, add_fruit)
    page.goto("/autocomplete?delay=0")

    page.get_by_role("combobox", name="Fruit").fill("ap")

    expect(page.get_by_role("option")).to_have_text(["Apple", "Apricot", "Apple pie (added by test)"])


def test_page_gives_up_when_api_keeps_failing(page: Page) -> None:
    calls: list[str] = []

    def service_down(route: Route) -> None:
        calls.append(route.request.url)
        route.fulfill(status=503, json={"error": "Service is down (mock)"})

    page.route("**/slow_api/data*", service_down)
    page.goto("/slow_api")

    page.get_by_role("button", name="Call the API").click()

    # Первая попытка и три повтора с паузой в секунду
    expect(page.get_by_role("status")).to_have_text(
        "Gave up after 4 attempts (last status 503)", timeout=10_000
    )
    expect(page.locator("#attempts li")).to_have_count(4)
    expect(page.locator("#attempts li").first).to_have_text("503: Service is down (mock)")
    assert len(calls) == 4


def test_images_can_be_blocked(page: Page) -> None:
    failed_requests: list[str] = []
    page.on("requestfailed", lambda request: failed_requests.append(request.url))
    # Так ускоряют тесты, которым картинки не нужны
    page.route(re.compile(r"\.(png|jpe?g|gif|svg)$"), lambda route: route.abort())

    page.goto("/hovers")

    avatar = page.get_by_alt_text("User Avatar").first
    assert avatar.evaluate("image => image.naturalWidth") == 0  # картинка не загрузилась
    assert any(url.endswith("avatar-blank.jpg") for url in failed_requests)


def test_javascript_error_on_page_is_caught(page: Page) -> None:
    # Ошибка случится во время загрузки страницы, поэтому ждать её начинаем до goto
    with page.expect_event("pageerror") as error_info:
        page.goto("/javascript_error")

    assert error_info.value.name == "TypeError"
