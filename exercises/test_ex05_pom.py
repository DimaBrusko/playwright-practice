"""Задание 5. Page Object Model. Теория: docs/06_pom.md, примеры: pages/, tests/test_auth.py

1. Создайте pages/dynamic_controls_page.py с классом DynamicControlsPage(BasePage):
   - PATH страницы;
   - локаторы: чекбокс, поле ввода, сообщение #message, кнопки;
   - методы-действия, например remove_checkbox(), add_checkbox(), enable_input(), disable_input().
2. Перепишите здесь тесты из задания 3 через этот page object.
   В тестах не должно остаться ни одного page.locator(...) или page.get_by_...(...).
3. Ответьте в комментарии внизу файла:
   - какие методы вы НЕ стали добавлять в page object и почему;
   - где у вас проверки (expect): в тесте или в page object, и почему так.

Запуск: pytest exercises/test_ex05_pom.py
"""
import pytest
from playwright.sync_api import Page


def test_checkbox_can_be_removed_and_added_back(page: Page) -> None:
    pytest.fail("Задание 5 не выполнено")


def test_input_can_be_enabled_and_disabled(page: Page) -> None:
    pytest.fail("Задание 5 не выполнено")


# Ответы на вопросы:
#
