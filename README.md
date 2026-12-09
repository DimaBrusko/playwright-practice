# playwright-python-practice

Учебный проект по плану «Playwright (Python) и повторение ООП»: автотесты на Playwright и pytest с Page Object Model, теория по всем темам плана и задания для самостоятельной работы.

- `tests/` — эталонные тесты: навигация, формы и валидация, ожидания, авторизация и cookies, сохранение сессии, перехват и подмена запросов, API.
- `pages/` — Page Object Model: `BasePage`, `LoginPage`, `DashboardPage`, `SignupPage` и компонент `FlashMessage`.
- `docs/` — теория: Playwright, pytest, POM, ООП, SOLID.
- `exercises/` — задания для самостоятельного решения.
- `GUIDE.md` — порядок работы на вечер: что читать, что запускать, что решать.

## Требования

- Python 3.11 или новее. Проверьте: `python3 --version`. `python3` из Xcode Command Line Tools в macOS обычно старый (3.9) и не подойдёт: поставьте свежий Python с python.org или через Homebrew.
- Интернет: тесты ходят на публичные учебные стенды.

## Установка

macOS и Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
```

Windows (PowerShell):

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
playwright install chromium
```

В PyCharm укажите `.venv` как интерпретатор проекта, а pytest — как тестовый раннер.

## Запуск

```bash
pytest                                     # все тесты: Chromium без окна
pytest -n auto                             # параллельно, по числу ядер
pytest -m "not slow"                       # без медленных тестов (ждут 5 секунд и больше)
pytest tests/test_auth.py                  # один файл
pytest tests/test_auth.py::test_logout     # один тест
pytest -k cookie -v                        # тесты, в имени которых есть «cookie»
pytest --headed --slowmo 300               # видимый браузер с замедлением
pytest --browser firefox --browser webkit  # другие браузеры (сначала: playwright install firefox webkit)
pytest --tracing on                        # трейсы для всех тестов, а не только упавших

playwright show-trace test-results/<папка теста>/trace.zip   # открыть трейс
playwright codegen https://the-internet.herokuapp.com        # записать действия в код
python scripts/sync_example.py                               # Playwright без pytest
```

Для упавших тестов трейс и скриншот сохраняются в `test-results/` автоматически: так настроено в `pytest.ini`.

Адреса стендов меняются без правки кода: `pytest --base-url http://localhost:9292` для UI-тестов и переменная окружения `API_BASE_URL` для API-тестов.

## Структура

```text
playwright-python-practice/
├── tests/
│   ├── test_navigation.py   # ссылки, история, SPA, новые вкладки, фреймы, скриншоты
│   ├── test_forms.py        # заполнение и отправка формы, ошибки валидации, таблицы, клавиатура
│   ├── test_waits.py        # автоожидание, таймауты, медленный и нестабильный сервер
│   ├── test_auth.py         # вход и выход, cookies, localStorage, storage_state, вход через API
│   ├── test_api.py          # REST API без браузера (JSONPlaceholder)
│   └── test_network.py      # перехват, подмена ответов, блокировка ресурсов, ошибки JS
├── pages/
│   ├── base_page.py         # общее для всех страниц
│   ├── login_page.py        # /login
│   ├── dashboard_page.py    # /secure — страница после входа
│   ├── signup_page.py       # /form_validation
│   └── components/
│       └── flash_message.py # сообщение #flash, общее для многих страниц
├── data/
│   └── users.py             # тестовые учётные данные
├── scripts/                 # Playwright без pytest: sync и async
├── docs/                    # теория по темам плана
├── exercises/               # задания
├── conftest.py              # общие фикстуры
├── pytest.ini               # настройки pytest и pytest-playwright
├── requirements.txt
├── GUIDE.md
└── README.md
```

## Архитектура

Слои и ответственность:

| Слой | Где | Отвечает за |
|---|---|---|
| Тесты | `tests/` | Сценарий и проверки (`expect`) |
| Page objects | `pages/` | Как найти элементы страницы и как с ней работать |
| Компоненты | `pages/components/` | Части интерфейса, общие для многих страниц |
| Фикстуры | `conftest.py`, начало тестовых модулей | Создание объектов и уборка за ними (Dependency Injection) |
| Данные | `data/` | Тестовые данные |
| Настройки | `pytest.ini`, переменные окружения, опции командной строки | Адреса стендов, браузер, артефакты |

Основные решения:

1. **Изоляция.** Каждый тест получает новый `BrowserContext`: cookies и хранилища не переходят из теста в тест, тесты можно запускать в любом порядке и параллельно.
2. **Вход один раз.** Фикстура `auth_state` входит через форму один раз за прогон и сохраняет сессию в файл. `logged_in_page` создаёт из этого файла новый контекст для каждого теста, которому нужен вход.
3. **Никаких `sleep`.** Ожидание — через автоожидание Playwright и проверки `expect`. Таймаут увеличен точечно, только там, где стенд медленный по замыслу.
4. **Проверки — в тестах, не в page objects.** Page object умеет находить и действовать, а что считать успехом, решает тест. Поэтому один и тот же `LoginPage` годится для позитивных и негативных сценариев.
5. **Наследование и композиция.** Страницы наследуются от `BasePage` на один уровень. Общие части интерфейса подключаются композицией: `self.flash = FlashMessage(page)`.
6. **POM там, где он окупается.** Page objects есть у страниц, к которым обращается несколько тестов: вход, закрытый раздел, форма регистрации. Тесты навигации, ожиданий и сети намеренно вызывают Playwright напрямую: они показывают его API, и каждой странице там хватает одного-двух тестов.
7. **Диагностика.** Для упавших тестов сохраняются трейс и скриншот; `--strict-markers` ловит опечатки в маркерах.

Подробно — в `docs/06_pom.md`.

## Соответствие плану

| Пункт плана | Где реализован |
|---|---|
| 1. Навигация и взаимодействие со страницами | `tests/test_navigation.py` |
| 2. Заполнение и отправка форм | `tests/test_forms.py`, `tests/test_auth.py` |
| 3. Проверка ошибок валидации | `tests/test_forms.py`: проверки браузера (HTML5) и ошибки сервера |
| 4. Авторизация и работа с cookies | `tests/test_auth.py` |
| 5. Сохранение состояния сессии | `conftest.py` (`auth_state`, `logged_in_page`), `tests/test_auth.py` |
| 6. Перехват сетевых запросов | `tests/test_network.py` |
| 7. Mock API responses | `tests/test_network.py` |
| 8. Page Object Model | `pages/` |
| 9. Pytest fixtures и параметризация | `conftest.py`, `tests/test_forms.py`, `tests/test_auth.py`, `tests/test_api.py` |
| 10. Обработка ошибок и диагностика | `tests/test_waits.py`, `tests/test_network.py`, `pytest.ini` (трейсы и скриншоты) |

Теория по разделам плана: 1.1 — `docs/01_basics.md`, 1.2 — `docs/02_locators.md`, 1.3 — `docs/03_waits.md`, 1.4 — `docs/05_advanced.md`, 1.5 — `docs/04_pytest.md`, раздел 3 — `docs/07_oop.md` и `docs/08_solid.md`, раздел 4 — `docs/06_pom.md`.

## Тестовые стенды

- [the-internet](https://the-internet.herokuapp.com) — набор учебных страниц от Sauce Labs. В репозитории стенда записано правило: адреса, id, классы и тексты существующих примеров не меняются, потому что на них опираются тысячи курсов. Поэтому тесты на нём стабильны.
- [JSONPlaceholder](https://jsonplaceholder.typicode.com) — учебный REST API. Запросы на изменение возвращают правдоподобный ответ, но ничего не сохраняют, поэтому тесты не мешают друг другу.

Оба стенда публичные и иногда отвечают медленно. Если тест упал по таймауту, сначала перезапустите его и посмотрите трейс.
