"""Задание 7. API для подготовки данных и фикстуры с очисткой.
Теория: docs/04_pytest.md (yield-фикстуры), docs/05_advanced.md (APIRequestContext).

У the-internet есть API для тестовых данных:
  POST   /api/users             тело {"username": "...", "password": "..."}  → 201
  DELETE /api/users/<username>                                                → 204
Созданный пользователь может войти на /login, а на /secure видно его имя (#username).
Пользователи сами удаляются через час, но убирать за собой — правило хорошего теста.

Запуск: pytest exercises/test_ex07_api_fixtures.py -v
"""
import pytest
from playwright.sync_api import Page, expect  # noqa: F401

# 7.1. Напишите здесь фикстуру api_user. Она:
#  - создаёт через API пользователя с уникальным именем, например f"student-{uuid4().hex[:8]}";
#  - проверяет, что сервер ответил 201;
#  - отдаёт тесту объект User из data/users.py (через yield);
#  - после теста удаляет пользователя через API.
# Для запросов подойдёт playwright.request.new_context(base_url=base_url)
# (base_url и playwright — готовые фикстуры). Не забудьте dispose().


def test_new_user_can_log_in(page: Page) -> None:
    """7.2. Войдите через LoginPage под пользователем из api_user и проверьте,
    что на /secure в #username его имя."""
    pytest.fail("Задание 7.2 не выполнено")


def test_duplicate_user_is_rejected(page: Page) -> None:
    """7.3. Повторно создайте пользователя с тем же именем, что у api_user.
    Ожидается статус 409 и тело {"error": "Username already exists"}."""
    pytest.fail("Задание 7.3 не выполнено")


def test_invalid_body_is_rejected(page: Page) -> None:
    """7.4. Параметризуйте тест двумя случаями:
    - нет username → 400, {"error": "username is required"};
    - нет password → 400, {"error": "password is required"}.
    """
    pytest.fail("Задание 7.4 не выполнено")
