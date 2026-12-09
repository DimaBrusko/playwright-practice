# Маршрут на вечер

Восемь шагов, примерно четыре с половиной часа. Каждый шаг устроен одинаково:

1. **Теория** — файл в `docs/`, 10–15 минут чтения. В конце каждого файла вопросы для самопроверки.
2. **Пример** — эталонный код в `tests/` или `scripts/`: прочитать и запустить.
3. **Задание** — файл в `exercises/`: написать самому.
4. **Ревью** — напишите в чат «шаг N готов». Я прочитаю ваши файлы и разберу решение: что хорошо, что исправить и почему. Если папка с проектом не подключена к чату, просто вставьте код в сообщение.

После каждого шага фиксируйте результат в Git: `git add -A && git commit -m "Шаг 2: локаторы"`.

| Шаг | Время | Теория | Пример | Задание |
|---|---|---|---|---|
| 0. Подготовка | 15 мин | — | весь `tests/` | запустить, сломать, открыть трейс |
| 1. Основы | 30 мин | `docs/01_basics.md` | `scripts/` | `ex01_first_script.py` |
| 2. Локаторы и действия | 40 мин | `docs/02_locators.md` | `test_navigation.py`, `test_forms.py` | `test_ex02_locators.py` |
| 3. Ожидания | 30 мин | `docs/03_waits.md` | `test_waits.py` | `test_ex03_waits.py` |
| 4. pytest | 30 мин | `docs/04_pytest.md` | `conftest.py`, `pytest.ini` | `test_ex04_pytest.py` |
| 5. Page Object Model | 30 мин | `docs/06_pom.md` | `pages/`, `test_auth.py` | `test_ex05_pom.py` |
| 6. Продвинутое | 45 мин | `docs/05_advanced.md` | `test_auth.py`, `test_network.py`, `test_api.py` | `test_ex06_network.py`, `test_ex07_api_fixtures.py` |
| 7. ООП и SOLID | 40 мин | `docs/07_oop.md`, `docs/08_solid.md` | — | `ex08_solid.py` |

**Если времени мало**, теорию прочитайте всю, а задания 4.3 и 7, бонусы и SOLID-рефакторинг из задания 8 оставьте на следующий раз. Ядро вечера — шаги 0–3, 5 и задание 6.

## Шаг 0. Подготовка

```bash
cd ~/PycharmProjects/playwright-python-practice
python3 --version                      # нужен 3.11 или новее
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
pytest
```

Должно пройти 57 тестов за одну-две минуты, в зависимости от сети. Если какие-то упали из-за таймаута, запустите ещё раз: тесты ходят на публичные стенды, и те иногда отвечают медленно.

Потом:

1. Посмотрите тесты глазами: `pytest tests/test_auth.py --headed --slowmo 300`.
2. Сломайте тест нарочно. В `tests/test_auth.py`, в тесте `test_successful_login`, замените ожидаемый текст `"You logged into a secure area!"` на любой другой и запустите `pytest tests/test_auth.py -k successful`.
3. Откройте трейс упавшего теста: `playwright show-trace test-results/tests-test-auth-py-test-successful-login-chromium/trace.zip`. Найдите упавший шаг, снимок страницы до и после него, вкладки Console и Network.
4. Верните текст и сделайте первый коммит: `git init && git add -A && git commit -m "Учебный проект"`.

## Шаг 1. Основы

- Прочитайте `docs/01_basics.md`.
- Запустите `python scripts/sync_example.py` и `python scripts/async_example.py`, прочитайте их код.
- Пять минут поиграйте с `playwright codegen https://the-internet.herokuapp.com`: покликайте и посмотрите, какие локаторы он предлагает.
- Задание: `exercises/ex01_first_script.py`.

## Шаг 2. Локаторы и действия

- `docs/02_locators.md`.
- Разберите `tests/test_navigation.py` и `tests/test_forms.py`: какие локаторы где использованы и почему.
- Задание: `exercises/test_ex02_locators.py`.

## Шаг 3. Ожидания

- `docs/03_waits.md`.
- `tests/test_waits.py`: обратите внимание, где таймаут увеличен и почему.
- Задание: `exercises/test_ex03_waits.py`.

## Шаг 4. pytest

- `docs/04_pytest.md`.
- Прочитайте `conftest.py` и `pytest.ini`. Найдите в тестах все фикстуры и параметризации.
- Задание: `exercises/test_ex04_pytest.py`.

## Шаг 5. Page Object Model

- `docs/06_pom.md`.
- Прочитайте `pages/` целиком и первую половину `tests/test_auth.py` до тестов с cookies.
- Задание: `exercises/test_ex05_pom.py`.

## Шаг 6. Продвинутые возможности

- `docs/05_advanced.md`.
- `tests/test_auth.py` (cookies, storage_state, вход через API), `tests/test_network.py`, `tests/test_api.py`.
- Задания: `exercises/test_ex06_network.py`, затем `exercises/test_ex07_api_fixtures.py`.

## Шаг 7. ООП и SOLID

- `docs/07_oop.md`, затем `docs/08_solid.md`.
- Задание: `exercises/ex08_solid.py`.

## Что вы должны уметь объяснить в конце

- Как устроены Browser, BrowserContext и Page и почему каждому тесту нужен новый контекст.
- Как выбрать локатор и почему локатор не «протухает».
- Чего Playwright ждёт сам, когда нужен явный таймаут и почему не `sleep`.
- Как устроены фикстуры, их scope и `conftest.py`; зачем параметризация.
- Как сохранить сессию и войти без формы; как перехватить и подменить запрос.
- Что такое Page Object Model, где граница между тестом и page object и как не переусложнить.
- Четыре принципа ООП и пять принципов SOLID — с примером нарушения и исправления для каждого.
