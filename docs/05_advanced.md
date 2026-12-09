# 5. Продвинутые возможности

## Cookies

```python
context.cookies()                         # все cookies контекста: список словарей
context.cookies("https://the-internet.herokuapp.com")  # только для адреса
context.add_cookies([{"name": "theme", "value": "dark", "url": base_url}])
context.clear_cookies()                   # все
context.clear_cookies(name="rack.session")  # выборочно: по name, domain, path
```

Поля cookie: `name`, `value`, `domain`, `path`, `expires` (-1 — до закрытия браузера), `httpOnly`, `secure`, `sameSite`. Cookie с `httpOnly` не видна JavaScript-коду страницы через `document.cookie`, и её не украсть через XSS. Это проверяет `test_session_cookie_is_http_only`.

## localStorage и sessionStorage

Отдельного API нет, работают через JavaScript на странице:

```python
page.evaluate("localStorage.setItem('theme', 'dark')")
page.evaluate("localStorage.getItem('theme')")
page.evaluate("sessionStorage.clear()")
```

Хранилище привязано к сайту (origin), поэтому сначала откройте страницу этого сайта. Записать значение до запуска скриптов страницы можно так: `context.add_init_script("localStorage.setItem('onboarding_done', '1')")`.

## storage_state: сохранить и восстановить сессию

- `context.storage_state(path="state.json")` сохраняет cookies и localStorage всех сайтов контекста. С `indexed_db=True` — ещё и IndexedDB. sessionStorage не сохраняется.
- `browser.new_context(storage_state="state.json")` создаёт контекст, который начинает с этими данными.

Как это сделано в проекте:

```text
auth_state (один раз за прогон):  новый контекст → вход через форму → state.json
logged_in_page (на каждый тест):   новый контекст из state.json → тест сразу залогинен
```

Вход через форму занимает секунды, и делать его перед каждым тестом расточительно. А раз каждый тест получает новый контекст, изоляция не страдает. Ограничения:

- сессия может истечь — тогда её создают заново;
- если сессии хранятся на сервере, тест, который выходит из аккаунта, может «разлогинить» и остальных. Такому тесту нужен свой вход, как в `test_logout`;
- в файле лежат настоящие токены сессии, его нельзя коммитить. Поэтому `.auth/` в `.gitignore`, а проект хранит файл во временной папке pytest.

## Вход через API

Быстрее, чем через форму. `page.request` (он же `context.request`) — HTTP-клиент, который делит cookies с браузерным контекстом:

```python
page.request.post("/api/sessions", data={"username": "tomsmith", "password": "SuperSecretPassword!"})
page.goto("/secure")   # уже залогинен
```

Это `test_login_through_api_is_shared_with_browser`. Отдельный клиент `playwright.request.new_context()` держит свои cookies, но его `storage_state()` тоже можно передать браузерному контексту.

Правило: форму входа проверяют через интерфейс в нескольких тестах (`test_auth.py`), а остальные тесты входят через API или storage_state.

## Перехват сетевых запросов

`page.route(шаблон, обработчик)` или `context.route(...)` отдаёт подходящие запросы в ваш обработчик. Обработчик обязан решить судьбу запроса:

| Вызов | Что происходит |
|---|---|
| `route.continue_(headers=..., post_data=...)` | Отпустить запрос к серверу, при желании изменив его |
| `route.fulfill(status=..., json=..., body=..., headers=...)` | Ответить самому; сервер не участвует |
| `route.fetch()`, затем `route.fulfill(response=..., json=...)` | Сходить на сервер и изменить его ответ |
| `route.abort()` | Оборвать запрос, как при сетевой ошибке |
| `route.fallback()` | Передать запрос следующему обработчику |

Шаблоны: glob (`"**/api/users*"`), регулярное выражение (`re.compile(r"\.(png|jpe?g)$")`) или функция от адреса. Обработчики проверяются в обратном порядке: последний добавленный срабатывает первым. Снять перехват: `page.unroute(шаблон)`, `page.unroute_all()`.

Примеры из `tests/test_network.py`:

```python
# Подменить ответ целиком
page.route("**/autocomplete/suggestions*", lambda route: route.fulfill(json=["Mockberry", "Mockfruit"]))

# Изменить настоящий ответ
def add_fruit(route: Route) -> None:
    response = route.fetch()
    route.fulfill(response=response, json=response.json() + ["Apple pie (added by test)"])

# Сломать сервис и посчитать обращения
def service_down(route: Route) -> None:
    calls.append(route.request.url)
    route.fulfill(status=503, json={"error": "Service is down (mock)"})

# Не грузить картинки
page.route(re.compile(r"\.(png|jpe?g|gif|svg)$"), lambda route: route.abort())
```

Важно:

- `route` перехватывает запросы браузера: страницы, `fetch`, XHR, картинки. Запросы через `page.request` и `playwright.request` он не видит.
- Если у сайта есть Service Worker, его запросы могут пройти мимо `route`. Тогда создайте контекст с `service_workers="block"`.
- `page.route_from_har("api.har", update=True)` один раз записывает настоящие ответы в HAR-файл, а потом отдаёт их из файла.

## Наблюдение за сетью без подмены

```python
page.on("request", lambda request: print(">>", request.method, request.url))
page.on("response", lambda response: print("<<", response.status, response.url))
page.on("requestfailed", lambda request: print("XX", request.url, request.failure))

with page.expect_response(lambda r: "/autocomplete/suggestions" in r.url) as response_info:
    page.get_by_role("combobox", name="Fruit").fill("ap")
response = response_info.value
response.status, response.json()
```

## API-тесты через Playwright

`APIRequestContext` умеет `get`, `post`, `put`, `patch`, `delete`, `head` и общий `fetch`. Параметры: `params=` (query string), `data=` (словарь уйдёт как JSON), `form=` (форма), `multipart=` (файлы), `headers=`.

Ответ: `status`, `ok` (код 200–299), `headers`, `json()`, `text()`, `body()`.

```python
response = api_request.post("/posts", data={"title": "Playwright", "body": "API testing", "userId": 1})
assert response.status == 201
expect(response).to_be_ok()   # при падении покажет тело ответа
```

- `fail_on_status_code=True` (в `new_context` или в запросе) — исключение на любой код 4xx и 5xx.
- Контекст нужно закрыть: `dispose()` (в проекте это делает фикстура `api_request`).

Когда API-тесты писать на Playwright, а когда на `requests` или `httpx`? Playwright удобен, когда UI и API смешаны в одном тесте: общие cookies, общие трейсы, одна зависимость. Для чисто API-набора тестов `requests`/`httpx` вместе с `pydantic` для проверки схем тоже хороший выбор.

## Моки: польза и риски

Польза:

- можно проверить состояния, которые трудно получить на настоящем сервере: ошибки 500 и 503, пустой и огромный список, медленный ответ;
- тест не зависит от нестабильного бэкенда;
- тесты быстрее.

Риск: мок может разойтись с настоящим API. Тест зелёный, а в продакшене всё сломано. Как снизить риск: часть тестов гонять на настоящем сервере, данные для моков брать из настоящих ответов (или из HAR), добавить контрактные тесты API.

## Ошибки и исключения

- `playwright.sync_api.Error` — базовый класс ошибок Playwright, `TimeoutError` — его наследник для таймаутов. Проваленная проверка `expect` даёт обычный `AssertionError`.
- В тестах исключения обычно не ловят: пусть тест упадёт с понятным сообщением. Ловят, когда ошибка ожидаема (`pytest.raises`, см. `test_errors_when_element_never_appears`) и в скриптах с повторами.
- Всплывашка, которая появляется когда угодно (баннер cookies, опрос), закрывается обработчиком, а не `try/except`:

```python
page.add_locator_handler(
    page.get_by_role("button", name="Accept all"),
    lambda button: button.click(),
)
```

- Ошибки JavaScript на странице: событие `pageerror` (`test_javascript_error_on_page_is_caught`), а `page.page_errors()` вернёт последние ошибки.
- Консоль: событие `console` (`message.type`, `message.text`), а `page.console_messages()` вернёт последние сообщения.
- Диалоги: событие `dialog` (см. docs/02_locators.md).

## Trace Viewer

Трейс — zip-архив со всем, что происходило в тесте: список действий, снимки DOM до и после каждого шага, скриншоты, запросы, консоль, строки исходного кода.

- Записать: `pytest --tracing=on` (все тесты) или `retain-on-failure` (только упавшие; так настроено в `pytest.ini`). Вручную: `context.tracing.start(screenshots=True, snapshots=True, sources=True)`, потом `context.tracing.stop(path="trace.zip")`.
- Открыть: `playwright show-trace test-results/<папка теста>/trace.zip` или перетащить файл на https://trace.playwright.dev — сайт открывает трейс прямо в браузере.
- Что смотреть: в списке действий выберите упавшее. Вкладки Before и After — снимки страницы, Call — чего ждал Playwright и сколько, а ещё Console, Network и Source.
- pytest-playwright 0.10 пишет в трейс и запросы через `playwright.request`.

## Отладка

| Способ | Когда |
|---|---|
| `PWDEBUG=1 pytest -s ...` | Playwright Inspector: шаги по одному, подсветка локаторов, таймауты отключены |
| `page.pause()` | Остановиться в нужном месте и открыть Inspector |
| `--headed --slowmo 500` | Посмотреть тест глазами |
| `playwright codegen URL` | Подобрать локатор кликом по элементу |
| Точка останова в PyCharm или VS Code | Обычный отладчик Python. В паузе можно вызывать `page.*` в консоли отладчика |
| `locator.highlight()` | Подсветить, что нашёл локатор (с окном браузера) |
| Журнал в тексте ошибки | Playwright пишет, чего ждал и что видел на странице |

## Вопросы для самопроверки

1. Что сохраняет storage_state и чего в нём нет?
2. Почему вход через storage_state не делает тесты зависимыми друг от друга?
3. Чем `route.fulfill` отличается от `route.fetch` + `fulfill`? Когда нужен `abort`?
4. Перехватит ли `page.route` запрос, отправленный через `page.request`? Почему?
5. Какие риски у тестов на моках и как их снизить?
6. Тест падает на CI, а у вас проходит. Что вы сделаете с трейсом?
