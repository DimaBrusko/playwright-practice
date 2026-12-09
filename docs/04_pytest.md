# 4. Интеграция с pytest

## pytest за пять минут

- **Поиск тестов**: файлы `test_*.py`, функции `test_*`, классы `Test*` без `__init__`. Где искать, задаёт `testpaths` в `pytest.ini`.
- **Проверки**: обычный `assert`. pytest переписывает его и при падении показывает подробную разницу значений.
- **Запуск**:

```bash
pytest                                   # всё из testpaths
pytest tests/test_auth.py                # один файл
pytest tests/test_auth.py::test_logout   # один тест
pytest -k "logout or cookie"             # по подстроке в имени
pytest -m slow                           # по маркеру
pytest -x                                # остановиться на первом падении
pytest --lf                              # только упавшие в прошлый раз
pytest -v -s                             # подробно и с выводом print
pytest --durations=5                     # пять самых медленных тестов
```

## Фикстуры

Фикстура — функция, которая готовит ресурс для теста. Тест просит её по имени аргумента, а pytest сам вызывает фикстуру и передаёт результат. Это внедрение зависимостей: тест не знает, как создаётся объект.

```python
@pytest.fixture
def login_page(page: Page) -> LoginPage:
    return LoginPage(page).open()

def test_logout(login_page: LoginPage): ...
```

`yield` разделяет подготовку и очистку. Код после `yield` выполнится, даже если тест упал:

```python
@pytest.fixture(scope="session")
def api_request(playwright: Playwright):
    context = playwright.request.new_context(base_url=API_BASE_URL)
    yield context          # здесь работают тесты
    context.dispose()      # очистка
```

Фикстуры могут использовать другие фикстуры: `login_page` берёт `page`, `auth_state` — `browser`. Фикстуру можно переопределить: объявите фикстуру с тем же именем ближе к тесту, в модуле или во вложенном `conftest.py`.

## Scope: время жизни фикстуры

| scope | Сколько раз создаётся | Примеры в проекте |
|---|---|---|
| `function` (по умолчанию) | На каждый тест | `page`, `context`, `login_page`, `logged_in_page` |
| `class` | На класс с тестами | |
| `module` | На файл | |
| `package` | На пакет | |
| `session` | Один раз на прогон (и на каждый воркер xdist) | `browser`, `playwright`, `auth_state`, `api_request` |

Фикстура может зависеть только от фикстур с таким же или более широким scope: session-фикстура не может взять `page`. Выбирайте самый широкий scope, при котором тесты не начинают зависеть друг от друга. Браузер дорого запускать, а своего состояния у него нет — значит, `session`. Вкладка хранит состояние — значит, `function`. `auth_state` входит один раз за прогон, но каждый тест получает новый контекст из сохранённого файла, поэтому изоляция сохраняется.

## conftest.py

- Фикстуры и хуки из `conftest.py` доступны всем тестам в этой папке и ниже, без импорта.
- Из `conftest.py` ничего не импортируют. Общий код кладут в обычные модули: `data/`, `pages/`.
- Можно держать несколько `conftest.py`: общий в корне и частные во вложенных папках.
- Там же пишут хуки pytest, например `pytest_runtest_makereport`, если нужен свой отчёт.

## Параметризация

```python
@pytest.mark.parametrize(
    ("username", "password", "message"),
    [
        ("no such user", VALID_USER.password, "Your username is invalid!"),
        (VALID_USER.username, "wrong-password", "Your password is invalid!"),
    ],
    ids=["unknown-username", "wrong-password"],
)
def test_login_with_invalid_credentials(login_page, username, password, message): ...
```

- Каждый набор значений — отдельный тест. `ids` дают понятные имена в выводе, и по ним работает `-k`.
- `pytest.param(..., id="...", marks=pytest.mark.xfail)` — свой id или маркер для одного набора.
- Несколько декораторов `parametrize` дают все сочетания значений.
- pytest-playwright сам параметризует тесты браузером: с `--browser chromium --browser firefox` каждый тест запустится дважды, отсюда `[chromium]` в именах.
- Косвенная параметризация (`indirect=True`) передаёт значение не в тест, а в фикстуру через `request.param`.

## Маркеры

- Встроенные: `skip`, `skipif`, `xfail`, `parametrize`, `usefixtures`.
- Свои: регистрируются в `pytest.ini` (`markers = ...`). С `--strict-markers` опечатка в имени маркера станет ошибкой. В проекте есть `@pytest.mark.slow`: `pytest -m "not slow"` пропустит медленные тесты.
- От pytest-playwright: `skip_browser("webkit")`, `only_browser("chromium")`, `browser_context_args(locale="de-DE")`.

## pytest.ini этого проекта

```ini
testpaths = tests                         # где искать тесты по умолчанию
pythonpath = .                            # корень проекта в sys.path: работают импорты pages/ и data/
base_url = https://the-internet.herokuapp.com
addopts = --strict-markers -ra --tracing=retain-on-failure --screenshot=only-on-failure
markers = slow: ...
```

Те же настройки можно хранить в `pyproject.toml` в разделе `[tool.pytest.ini_options]`.

## Что даёт pytest-playwright

Фикстуры:

| Фикстура | scope | Что это |
|---|---|---|
| `playwright` | session | Объект Playwright |
| `browser_type` | session | chromium, firefox или webkit — по `--browser` |
| `browser` | session | Запущенный браузер |
| `browser_type_launch_args` | session | Параметры запуска браузера |
| `browser_context_args` | session | Параметры нового контекста: base_url, viewport и другие. Можно переопределить |
| `new_context` | function | Функция, создающая дополнительные контексты. Закроет их сама |
| `context` | function | Новый контекст на каждый тест |
| `page` | function | Новая вкладка в этом контексте |
| `base_url` | session | Из `pytest.ini` или `--base-url` |
| `browser_name`, `is_chromium`, `is_firefox`, `is_webkit` | session | Какой браузер сейчас |
| `output_path` | function | Папка для артефактов текущего теста |

Опции командной строки:

| Опция | Что делает |
|---|---|
| `--headed` | Видимый браузер |
| `--browser chromium\|firefox\|webkit` | Браузер; можно указать несколько раз |
| `--browser-channel chrome\|msedge` | Установленный Chrome или Edge |
| `--slowmo 500` | Пауза перед каждым действием, мс |
| `--device "Pixel 10"` | Эмуляция устройства: размер экрана, user agent, касания |
| `--tracing on\|off\|retain-on-failure` | Трейсы |
| `--screenshot on\|off\|only-on-failure` | Скриншот в конце теста |
| `--video on\|off\|retain-on-failure` | Видео |
| `--output test-results` | Папка для артефактов |
| `--base-url URL` | Адрес приложения |

Изменить параметры контекста для всего прогона:

```python
@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {**browser_context_args, "viewport": {"width": 1920, "height": 1080}, "locale": "ru-RU"}
```

Для одного теста — маркером: `@pytest.mark.browser_context_args(locale="de-DE", timezone_id="Europe/Berlin")` (задание 4).

## Headless и headed

По умолчанию браузер работает без окна (headless): так быстрее, и только так можно на CI. Для Chromium в этом режиме используется облегчённая сборка chromium-headless-shell. С окном (`--headed`) удобнее отлаживать. Поведение почти одинаковое, редкие различия бывают в шрифтах и графике.

## Параллельный запуск

pytest-xdist: `pytest -n auto` (по числу ядер) или `pytest -n 4`. Каждый воркер — отдельный процесс со своим браузером и своими session-фикстурами. Условие одно: тесты независимы. Нет общих изменяемых данных, данные уникальны, порядок не важен. В этом проекте последовательный прогон идёт около минуты, параллельный — заметно быстрее, но не меньше самого долгого теста.

## Организация тестового окружения

- Настройки — в `pytest.ini`, переменных окружения (`API_BASE_URL`) и опциях (`--base-url`). Тогда одни и те же тесты идут на разных стендах без правки кода.
- Секреты — только из переменных окружения, не в коде.
- Данные в `data/`, page objects в `pages/`, фикстуры в `conftest.py`.
- Артефакты в `test-results/`, папка в `.gitignore`.
- На CI: `pip install -r requirements.txt && playwright install --with-deps chromium && pytest -n auto`.

## Вопросы для самопроверки

1. Чем фикстура лучше функции `setup()`, которую вызывают в начале каждого теста?
2. Почему `page` живёт один тест, а `browser` — весь прогон? Что сломается, если сделать `page` session-фикстурой?
3. Как `auth_state` экономит время и почему тесты при этом не зависят друг от друга?
4. Что будет с session-фикстурой при `pytest -n 4`?
5. Как запустить только тесты входа в Firefox с видимым браузером?
6. Зачем нужен `--strict-markers`?
7. Почему в тестах нельзя импортировать из `conftest.py`?
