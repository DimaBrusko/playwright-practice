# 2. Локаторы и взаимодействие со страницей

## Локатор — описание, а не элемент

`page.get_by_role("button", name="Login")` ничего не ищет в момент вызова. Это описание: «кнопка с именем Login». Поиск происходит при каждом действии или проверке, и каждый раз заново. Отсюда два следствия:

- нет «протухших» элементов, как StaleElementReferenceException в Selenium: если страница перерисовалась, локатор просто найдёт новый элемент;
- локаторы можно создавать заранее, до открытия страницы. Так сделано в page objects: локаторы создаются в `__init__` (`pages/login_page.py`).

**Строгость (strict mode).** Если при действии локатор нашёл больше одного элемента, Playwright не выберет «первый попавшийся», а упадёт с ошибкой *strict mode violation* и перечислит найденное. Это защита от неоднозначных локаторов. Как исправить: уточнить локатор, искать внутри другого локатора или явно взять `.first`, `.nth(i)`.

## Какой локатор выбрать

Порядок, который рекомендует Playwright:

1. `get_by_role` — по роли и доступному имени: так элемент видят пользователь и экранный диктор.
2. `get_by_label` — поле формы по подписи.
3. `get_by_placeholder` — поле по подсказке внутри.
4. `get_by_text` — по видимому тексту, для неинтерактивных элементов.
5. `get_by_alt_text`, `get_by_title` — картинки и элементы с атрибутом title.
6. `get_by_test_id` — по атрибуту `data-testid`, о котором договорились с разработчиками.
7. CSS и XPath через `locator()` — когда ничего выше не подходит.

Почему так: локаторы по роли и подписи переживают смену классов и вложенности. А если они перестали находить элемент, значит, сломалась доступность страницы, и это тоже полезный сигнал.

## Методы get_by_*

Примеры со страниц the-internet из этого проекта:

```python
page.get_by_role("button", name="Login")                     # <button>…Login…</button>
page.get_by_role("heading", name="Secure Area", exact=True)  # точное совпадение имени
page.get_by_role("link", name="Form Authentication")
page.get_by_role("checkbox")                                 # все чекбоксы страницы
page.get_by_role("combobox", name="Fruit")                   # role="combobox" + <label>Fruit</label>
page.get_by_label("Username")                                # <label for="username">Username</label>
page.get_by_placeholder("Type a name or a word from the description")
page.get_by_text("No examples match.")
page.get_by_alt_text("User Avatar")
page.get_by_test_id("submit")                                # data-testid="submit"
```

**Как сравнивается текст.** По умолчанию — как подстрока, без учёта регистра, лишние пробелы схлопываются. `exact=True` — строка целиком и с учётом регистра. Можно передать регулярное выражение: `name=re.compile(r"^Log")`.

Ловушка из проекта: на `/secure` есть заголовок «Secure Area» и подзаголовок «Welcome to the Secure Area...». Без `exact=True` под `name="Secure Area"` попадают оба, и действие упадёт со strict mode violation. Поэтому в `DashboardPage` стоит `exact=True`.

**Роли.** Многие роли у элементов есть по умолчанию: `button` — у `<button>`, `link` — у `<a href>`, `heading` — у `<h1>`…`<h6>`, `checkbox`, `radio`, `textbox` — у соответствующих `<input>`, `combobox` — у `<select>`, `row`, `cell`, `columnheader` — у таблиц, `navigation` — у `<nav>`. Имя берётся из текста, `aria-label`, `<label>`, `alt`. Скрытые элементы `get_by_role` не находит (включить их можно через `include_hidden=True`).

Посмотреть роли и имена можно во вкладке Accessibility в DevTools, через `playwright codegen` или методом `locator.aria_snapshot()`.

## CSS и XPath

```python
page.locator("#username")                        # по id
page.locator(".flash.error")                     # по классам
page.locator("input[value='tennis']")            # по атрибуту
page.locator("#table1 tbody tr td:nth-child(1)") # структура таблицы
page.locator("#signup input:invalid")            # псевдокласс CSS
page.locator("xpath=//table[@id='table1']//td[text()='Doe']")
```

Строку, которая начинается с `//`, Playwright сам считает XPath. XPath — крайний случай: он длинный, хрупкий и не заходит в shadow DOM. CSS в Playwright проходит в открытые shadow root сам.

## Уточнение и цепочки

```python
row = page.locator("#table2 tbody tr").filter(has_text="Conway")  # строка с текстом
row.locator(".email")                                             # поиск внутри найденного

figure = page.locator(".figure").filter(has=page.get_by_role("heading", name="name: user2"))
page.locator("#content li").filter(visible=True)                  # только видимые

items.first, items.last, items.nth(1)                             # по позиции

page.get_by_role("button").and_(page.get_by_title("Subscribe"))   # оба условия
page.get_by_role("button", name="New").or_(page.get_by_text("Confirm"))  # любое из двух
```

Сужать область поиска — лучший способ избежать неоднозначности. В `tests/test_navigation.py` ссылки SPA ищутся только внутри меню:

```python
menu = page.get_by_role("navigation", name="SPA")
menu.get_by_role("link", name="About").click()
```

## Коллекции

```python
items = page.locator("#content li")
items.count()                 # сколько сейчас — без ожидания
items.all()                   # список локаторов, чтобы пройти циклом
items.all_inner_texts()       # тексты всех элементов
expect(items).to_have_count(3)                                 # с ожиданием
expect(items).to_have_text(["Bach", "Conway", "Doe", "Smith"]) # все тексты по порядку
```

`count()`, `all()`, `all_inner_texts()` возвращают состояние на текущий момент и ничего не ждут. Для проверок используйте `expect`.

## Действия

| Метод | Что делает |
|---|---|
| `click()` | Клик. Варианты: `dblclick()`, `click(button="right")`, `click(modifiers=["Shift"])` |
| `fill("текст")` | Очищает поле и вставляет текст целиком, одним событием |
| `press_sequentially("текст", delay=100)` | Печатает по символу. Нужен полям, которые реагируют на каждую клавишу. Старое имя — `type()`, оно устарело |
| `press("Enter")`, `press("Control+A")` | Клавиша или сочетание в элемент. `page.keyboard.press(...)` — в страницу целиком |
| `check()`, `uncheck()`, `set_checked(True)` | Чекбоксы и радиокнопки. Ничего не делают, если состояние уже нужное, в отличие от `click()` |
| `select_option("2")`, `select_option(label="Option 2")` | Выбор в `<select>` по value или по тексту |
| `hover()` | Навести курсор |
| `set_input_files("file.txt")` | Файл в `<input type="file">` |
| `drag_to(target)` | Перетащить на другой элемент |
| `clear()` | Очистить поле |

Чтение: `inner_text()`, `text_content()`, `input_value()`, `get_attribute()`, `is_checked()`, `is_visible()`. Эти методы возвращают значение сразу и ничего не ждут, поэтому для проверок нужен `expect`.

## Формы, таблицы, списки

- Форма с проверками браузера и сервера — `pages/signup_page.py` и `tests/test_forms.py`.
- Таблица: сортировка по клику на заголовок и поиск строки по тексту — `test_table_sorts_by_column`, `test_find_table_row_by_text`.
- Список с фильтром — `test_filter_hides_examples_that_do_not_match`.

## Навигация

```python
response = page.goto("/status_codes/404")   # ждёт событие load и возвращает Response
response.status                             # 404
page.go_back(); page.go_forward(); page.reload()
expect(page).to_have_url(re.compile(r"/secure$"))
expect(page).to_have_title("New Window")
page.goto("/", wait_until="domcontentloaded")  # не ждать картинки и прочие ресурсы
```

В одностраничных приложениях (SPA) адрес меняется без загрузки страницы, поэтому ждите адрес или элементы, а не события загрузки: `test_spa_changes_url_without_page_reload`.

## Вкладки и окна

```python
with page.expect_popup() as popup_info:
    page.get_by_role("link", name="Click Here").click()
new_tab = popup_info.value
```

Ждать начинаем до клика: вкладка может открыться раньше, чем мы начнём её ждать, и событие будет потеряно. Так же устроены `expect_response`, `expect_request`, `expect_event`. Все вкладки контекста — в `context.pages`, а любую новую вкладку ловит `context.expect_page()`.

## iframe

```python
editor = page.frame_locator("#mce_0_ifr")                   # редактор на /tinymce
editor.locator("#tinymce").fill("Hello")
page.locator("#mce_0_ifr").content_frame.locator("#tinymce")  # то же через обычный локатор
page.frame(name="frame-bottom")                             # объект Frame по имени
```

Вложенные фреймы проходят цепочкой: `test_text_inside_nested_frames`.

## Скриншоты

```python
page.screenshot(path="page.png")                       # видимая часть
page.screenshot(path="full.png", full_page=True)       # вся страница с прокруткой
page.locator("#table1").screenshot(path="table.png")   # один элемент
page.screenshot(path="clean.png", mask=[page.locator(".ad")])  # закрасить меняющиеся блоки
```

Скриншот упавшего теста pytest-playwright делает сам: так настроено в `pytest.ini` (`--screenshot=only-on-failure`).

## Диалоги alert, confirm, prompt

По умолчанию Playwright сам закрывает диалоги, нажимая «Отмена». Чтобы ответить по-своему, подпишитесь до действия:

```python
page.once("dialog", lambda dialog: dialog.accept("мой ответ"))
page.get_by_role("button", name="Click for JS Prompt").click()
```

Если подписались, обработчик обязан вызвать `accept()` или `dismiss()`, иначе страница зависнет на диалоге.

## Вопросы для самопроверки

1. Что такое strict mode violation? Назовите три способа его исправить.
2. Почему `get_by_role("heading", name="Secure Area")` находит два элемента?
3. Чем `fill` отличается от `press_sequentially`? Когда нужен второй?
4. Почему `count()` плохо подходит для проверки сразу после действия?
5. Почему ожидание новой вкладки начинают до клика?
6. Как найти ячейку Email в строке таблицы, где фамилия Doe?
7. Чем `check()` лучше `click()` для чекбокса?
