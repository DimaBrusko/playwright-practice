"""Задание 1. Скрипт без pytest. Теория: docs/01_basics.md, образец: scripts/sync_example.py

Напишите скрипт, который сам управляет браузером:
1. Запускает Chromium с видимым окном (headless=False) и замедлением slow_mo=300.
2. Создаёт контекст с base_url и открывает в нём страницу /checkboxes.
3. Отмечает первый чекбокс и снимает отметку со второго.
4. Печатает состояние обоих чекбоксов (метод is_checked()).
5. Сохраняет скриншот страницы в файл checkboxes.png.
6. Закрывает контекст и браузер.

Подсказки:
- У этих чекбоксов нет подписей <label>, поэтому get_by_label не сработает.
  Посмотрите, что находит page.get_by_role("checkbox") и как взять из найденного n-й элемент.
- check() и uncheck() ничего не делают, если чекбокс уже в нужном состоянии. Чем это лучше click()?

Бонус: прогоните тот же сценарий в Firefox и WebKit циклом по p.chromium, p.firefox, p.webkit.
Сначала установите браузеры: python -m playwright install firefox webkit

Запуск: python exercises/ex01_first_script.py
"""
from playwright.sync_api import sync_playwright

BASE_URL = "https://the-internet.herokuapp.com"


def main() -> None:
    with sync_playwright() as p:
        raise NotImplementedError("Задание 1 ещё не выполнено: напишите код вместо этой строки")


if __name__ == "__main__":
    main()
