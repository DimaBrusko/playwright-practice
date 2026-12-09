"""Тестовые пользователи.

Данные отделены и от тестов, и от page objects: если учётка на стенде изменится,
править придётся одно место.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class User:
    username: str
    password: str


# Логин и пароль напечатаны на самой странице /login: это учебный стенд, не секрет.
# Настоящие пароли в репозиторий не кладут: их берут из переменных окружения.
VALID_USER = User(username="tomsmith", password="SuperSecretPassword!")
