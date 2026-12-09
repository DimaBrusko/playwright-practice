"""Задание 2. Локаторы и действия. Теория: docs/02_locators.md, примеры: tests/test_navigation.py, tests/test_forms.py

Правила для всех заданий с тестами:
- проверяйте через expect(), а не assert: expect сам дождётся нужного состояния;
- выбирайте локаторы в порядке из теории: роль и подпись лучше CSS, CSS лучше XPath;
- удалите строку pytest.fail(...) и напишите тест на её месте.

Запуск: pytest exercises/test_ex02_locators.py
"""
import pytest
from playwright.sync_api import Page, expect  # noqa: F401  (expect понадобится в решении)


def test_dropdown(page: Page) -> None:
    """/dropdown: выберите «Option 2» по тексту варианта.

    Проверьте, что значение списка стало "2".
    Подсказка: select_option(label=...) и to_have_value.
    """
    pytest.fail("Задание 2.1 не выполнено")


def test_radio_buttons(page: Page) -> None:
    """/radio_buttons:

    1. Выберите цвет Red через подпись и проверьте #result: "Color: red, Sport: none".
    2. Выберите спорт Tennis. Подписей у этих кнопок нет: найдите кнопку по атрибуту value.
       Ожидаемый #result: "Color: red, Sport: tennis".
    3. Проверьте, что Hockey выбрать нельзя (to_be_disabled).
    """
    pytest.fail("Задание 2.2 не выполнено")


def test_add_and_remove_elements(page: Page) -> None:
    """/add_remove_elements/: нажмите «Add Element» три раза — кнопок Delete должно стать 3.

    Удалите одну — должно остаться 2. Количество проверяйте через to_have_count.
    """
    pytest.fail("Задание 2.3 не выполнено")


def test_hover_shows_caption(page: Page) -> None:
    """/hovers: наведите курсор на второй аватар.

    Проверьте, что появилась подпись "name: user2", а у ссылки «View profile» адрес /users/2.
    До наведения подпись скрыта: проверьте и это.
    Подсказка: hover(), nth(), локатор внутри локатора (figure.get_by_role(...)).
    """
    pytest.fail("Задание 2.4 не выполнено")
