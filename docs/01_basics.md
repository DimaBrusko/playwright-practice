# 1. Основы Playwright

## Что это и зачем

Playwright — библиотека Microsoft для управления браузером из кода. API одинаковый для Python, JavaScript/TypeScript, Java и .NET. Для чего её используют:

- **e2e-тесты** веб-приложений: открыть страницу, нажать, ввести, проверить результат (главный сценарий);
- **API-тесты**: в Playwright есть свой HTTP-клиент, и его можно смешивать с UI в одном тесте;
- скриншоты и PDF, сбор данных с сайтов, автоматизация рутинных действий в браузере.

## Чем Playwright отличается от Selenium

| | Selenium | Playwright |
|---|---|---|
| Связь с браузером | Протокол WebDriver (стандарт W3C) через отдельный драйвер: chromedriver, geckodriver. Каждая команда — отдельный HTTP-запрос | Одно постоянное соединение и свой протокол. Для Chromium он работает поверх Chrome DevTools Protocol, для Firefox и WebKit Playwright использует свои сборки браузеров |
| Ожидания | Пишутся вручную: implicit и explicit waits | Встроены: перед каждым действием Playwright ждёт готовности элемента, а `expect()` повторяет проверку сам |
| Изоляция тестов | Обычно новый браузер на тест, это медленно | `BrowserContext` — новый «профиль» за миллисекунды |
| Браузеры | Установленные Chrome, Firefox, Edge, Safari | Свои сборки Chromium, Firefox и WebKit, плюс установленные Chrome и Edge через `channel` |
| Что есть из коробки | Управление браузером | Перехват сети, API-клиент, трейсы, запись тестов (codegen), эмуляция устройств |
| Экосистема | Больше языков, Selenium Grid, Appium для мобильных, огромное сообщество | Четыре языка, проект моложе (2020), быстро развивается |

Selenium не «хуже»: это стандарт с широкой поддержкой, например настоящего Safari. Сам Selenium сейчас переходит на двусторонний протокол WebDriver BiDi, так что разница сокращается. Но для тестов веб-приложений Playwright даёт больше готового, и тесты на нём обычно стабильнее за счёт автоожидания.

## Архитектура: Browser → BrowserContext → Page

```text
Ваш код на Python
   │  (pipe)
Драйвер Playwright: Node.js-процесс, он лежит внутри pip-пакета
   │  (протокол браузера)
Browser — процесс браузера. Запуск дорогой, около секунды
 ├── BrowserContext — изолированный профиль: cookies, localStorage, кэш, разрешения.
 │    │                Создаётся за миллисекунды
 │    ├── Page — вкладка
 │    │    └── Frame — главный фрейм страницы и все iframe внутри
 │    └── Page
 └── BrowserContext — другой профиль: ничего не знает о первом
```

Главное здесь — **контекст**. Два контекста одного браузера изолированы так же, как два разных браузера: у них разные cookies и хранилища. Поэтому тесту не нужен новый браузер, достаточно нового контекста. Так и работает pytest-playwright: браузер запускается один раз на прогон, а контекст и вкладка создаются заново для каждого теста. Тесты не видят cookies друг друга и не зависят от порядка запуска.

Вся цепочка вручную — в `scripts/sync_example.py`:

```python
with sync_playwright() as p:                      # драйвер
    browser = p.chromium.launch(headless=False)   # процесс браузера
    context = browser.new_context(base_url=BASE_URL)  # профиль
    page = context.new_page()                     # вкладка
    page.goto("/login")
```

## Браузеры

- **Chromium** — основа Chrome и Edge. Флаг `--browser-channel chrome` или `msedge` запускает установленный у вас Chrome или Edge вместо сборки Playwright.
- **Firefox** — сборка Firefox, подготовленная для Playwright.
- **WebKit** — движок Safari, но не сам Safari. Позволяет проверить поведение «как в Safari» даже на Linux и Windows.

Версии браузеров привязаны к версии пакета `playwright`. После его обновления всегда выполняйте `playwright install`, иначе тест упадёт с ошибкой «Executable doesn't exist».

## Sync API и Async API

Методы одни и те же, разница в способе вызова:

```python
# sync
from playwright.sync_api import sync_playwright
page.goto("/login")

# async
from playwright.async_api import async_playwright
await page.goto("/login")
```

- **Sync** — для тестов и простых скриптов. pytest-playwright работает с ним.
- **Async** — когда нужно делать много дел одновременно (например, открыть сто страниц параллельно) или встроить Playwright в асинхронное приложение. Пример с `asyncio.gather` — в `scripts/async_example.py`.

Sync API нельзя вызывать внутри уже запущенного цикла asyncio, например в Jupyter: Playwright выдаст ошибку и предложит async API. Для асинхронных pytest-тестов есть отдельный плагин pytest-playwright-asyncio.

## Установка

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium        # или playwright install — все три браузера
```

На Linux-сервере CI добавьте `--with-deps`: команда поставит и системные библиотеки, которые нужны браузерам.

## Инструменты, которые пригодятся с первого дня

- `playwright codegen https://the-internet.herokuapp.com` — откроет браузер и окно Inspector. Вы кликаете, а Playwright пишет код. С `--target python-pytest` код будет в стиле pytest. Хорош для подбора локаторов, но готовый код нужно чистить.
- `PWDEBUG=1 pytest -s tests/test_auth.py -k logout` — запуск с Inspector: тест идёт по шагам, а найденные локаторами элементы подсвечиваются.
- `page.pause()` в коде — остановка в нужном месте с открытием Inspector.
- `pytest --headed --slowmo 500` — видимый браузер и пауза перед каждым действием.

## Вопросы для самопроверки

1. Чем BrowserContext отличается от Page? Почему тесту нужен новый контекст, а не новый браузер?
2. Почему в Playwright не нужно писать ожидание перед кликом?
3. Когда вы выберете async API вместо sync?
4. Что случится, если обновить пакет playwright и не выполнить `playwright install`?
5. Чем WebKit в Playwright отличается от Safari?
6. Назовите три возможности Playwright, которых нет в Selenium «из коробки».
