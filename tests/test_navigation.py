"""Навигация: переходы по ссылкам, история браузера, SPA, новые вкладки, фреймы, скриншоты."""
from pathlib import Path

from playwright.sync_api import Page, expect


def test_link_on_home_page_opens_example(page: Page, base_url: str) -> None:
    page.goto("/")
    page.get_by_role("link", name="Form Authentication").click()

    expect(page).to_have_url(f"{base_url}/login")
    expect(page.get_by_role("heading", name="Login Page")).to_be_visible()

    page.go_back()
    expect(page.get_by_role("heading", name="Welcome to the-internet")).to_be_visible()


def test_filter_hides_examples_that_do_not_match(page: Page) -> None:
    page.goto("/")
    examples = page.locator("#content li")
    total = examples.count()
    search = page.get_by_placeholder("Type a name or a word from the description")

    search.fill("nested frames")
    expect(page.get_by_role("link", name="Nested Frames")).to_be_visible()
    expect(page.get_by_role("link", name="Form Authentication")).to_be_hidden()
    # to_have_count и not_to_have_count сами повторяют проверку, пока список не обновится
    expect(examples.filter(visible=True)).not_to_have_count(total)

    search.fill("no such example")
    expect(page.get_by_text("No examples match.")).to_be_visible()


def test_spa_changes_url_without_page_reload(page: Page, base_url: str) -> None:
    page.goto("/spa")
    # Ищем ссылки только внутри меню SPA: на странице есть и другие ссылки, например
    # "The Internet: home", которую get_by_role("link", name="Home") тоже нашёл бы.
    menu = page.get_by_role("navigation", name="SPA")

    menu.get_by_role("link", name="About").click()

    expect(page).to_have_url(f"{base_url}/spa/about")
    expect(page.locator("#view-title")).to_have_text("About")
    expect(menu.get_by_role("link", name="About")).to_have_attribute("aria-current", "page")
    expect(page.locator("#page-loads")).to_contain_text("without a reload: 1")

    page.go_back()
    expect(page).to_have_url(f"{base_url}/spa")
    expect(page.locator("#view-title")).to_have_text("Home")


def test_link_opens_new_tab(page: Page) -> None:
    page.goto("/windows")

    # Новая вкладка появится во время клика, поэтому ждать её начинаем ДО клика
    with page.expect_popup() as popup_info:
        page.get_by_role("link", name="Click Here").click()
    new_tab = popup_info.value

    expect(new_tab).to_have_title("New Window")
    expect(new_tab.get_by_role("heading", name="New Window")).to_be_visible()
    assert len(page.context.pages) == 2


def test_text_inside_nested_frames(page: Page) -> None:
    page.goto("/nested_frames")

    top = page.frame_locator("frame[name='frame-top']")
    expect(top.frame_locator("frame[name='frame-middle']").locator("#content")).to_have_text("MIDDLE")
    expect(page.frame_locator("frame[name='frame-bottom']").locator("body")).to_have_text("BOTTOM")


def test_page_and_element_screenshots(page: Page, output_path: str) -> None:
    page.goto("/tables")
    folder = Path(output_path)

    page_shot = folder / "tables-page.png"
    table_shot = folder / "table1.png"
    page.screenshot(path=page_shot, full_page=True)
    page.locator("#table1").screenshot(path=table_shot)

    assert page_shot.stat().st_size > 0
    assert table_shot.stat().st_size > 0
