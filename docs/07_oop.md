# 7. ООП в Python

## Классы и экземпляры

Класс — шаблон, экземпляр — объект, созданный по этому шаблону. У экземпляра свои атрибуты (`self.x` в `__init__`), у класса — общие для всех экземпляров. Методы бывают обычные (получают `self`), методы класса (`cls`) и статические (ничего не получают).

Частая ошибка — изменяемый атрибут класса:

```python
class Cart:
    items = []                    # один список на ВСЕ корзины

    def add(self, item):
        self.items.append(item)

a, b = Cart(), Cart()
a.add("apple")
print(b.items)                    # ['apple'] — чужая корзина тоже изменилась
```

Исправление: создавать список в `__init__` (`self.items = []`), тогда у каждого экземпляра он свой.

## `__init__` и `super()`

`__init__` настраивает уже созданный объект. Сам объект создаёт `__new__`, его переопределяют редко. `super()` вызывает метод следующего класса в порядке разрешения методов (MRO):

```python
class LoginPage(BasePage):
    def __init__(self, page):
        super().__init__(page)    # без этого не будет self.page и self.flash
        self.login_button = page.get_by_role("button", name="Login")
```

При множественном наследовании `super()` ведёт не обязательно к родителю, а к следующему классу в `ClassName.__mro__`. Поэтому в иерархиях с несколькими родителями все классы должны вызывать `super()` согласованно.

## Четыре принципа

### Инкапсуляция

**Зачем.** Объект сам следит за своим состоянием и не даёт привести себя в неправильное состояние. Снаружи им пользуются через методы и свойства, не трогая внутренности.

**В Python** строгого `private` нет, есть соглашения: `_name` — «внутреннее, не трогайте»; `__name` — искажение имени (`_Account__name`), чтобы не столкнуться с атрибутом наследника. Это защита от случайностей, а не от злого умысла.

```python
class Account:
    def __init__(self, owner: str) -> None:
        self.owner = owner
        self._balance = 0

    @property
    def balance(self) -> int:          # читать можно, записать напрямую нельзя
        return self._balance

    def deposit(self, amount: int) -> None:
        if amount <= 0:
            raise ValueError("Сумма должна быть положительной")
        self._balance += amount

    def withdraw(self, amount: int) -> None:
        if amount > self._balance:
            raise ValueError("Недостаточно средств")
        self._balance -= amount
```

**Какие проблемы решает.** Правила (баланс не уходит в минус) проверяются в одном месте. Внутреннее устройство можно поменять, не ломая код, который пользуется классом.

**Типичные ошибки:** геттеры и сеттеры на всё в стиле Java (в Python начинают с обычного атрибута и при необходимости превращают его в `property`); возврат внутреннего изменяемого списка, который снаружи можно испортить (отдавайте копию или кортеж); `__` у всех атрибутов «для безопасности».

### Наследование

**Зачем.** Наследник получает атрибуты и методы родителя и может их расширить или переопределить.

```python
class BasePage:
    PATH = "/"
    def __init__(self, page): self.page = page
    def open(self):
        self.page.goto(self.PATH)
        return self

class LoginPage(BasePage):
    PATH = "/login"               # переопределили только то, что отличается
```

**Какие проблемы решает.** Общий код и общий интерфейс в одном месте.

**Типичные ошибки:**

- наследование ради кода, а не ради смысла. `class Stack(list)` получает `insert()` в любую позицию, и стек перестаёт быть стеком;
- глубокие иерархии, в которых не понять, откуда пришёл метод;
- хрупкий базовый класс: правка родителя ломает наследников;
- наследник, который «выключает» поведение родителя (это нарушение LSP, см. docs/08_solid.md).

### Полиморфизм

**Зачем.** Один интерфейс — разные реализации. Вызывающий код не знает конкретный тип и не проверяет его.

```python
from typing import Protocol

class Notifier(Protocol):
    def send(self, text: str) -> None: ...

class SlackNotifier:
    def send(self, text: str) -> None:
        print(f"[Slack] {text}")

class EmailNotifier:
    def send(self, text: str) -> None:
        print(f"[Email] {text}")

def notify_all(notifiers: list[Notifier], text: str) -> None:
    for notifier in notifiers:
        notifier.send(text)       # какой именно send — решает объект

notify_all([SlackNotifier(), EmailNotifier()], "Сборка упала")
```

Полиморфизм операторов — специальные методы: `len()` вызывает `__len__`, `+` — `__add__`, `==` — `__eq__`.

**Какие проблемы решает.** Заменяет цепочки `if isinstance(...)` и `if type == ...`. Новый тип добавляется новым классом, без правки вызывающего кода.

**Типичные ошибки:** проверки `isinstance` вместо общего метода; методы с одинаковым именем, но разным смыслом или сигнатурой.

### Абстракция

**Зачем.** Показать главное и спрятать детали; описать контракт без реализации.

```python
from abc import ABC, abstractmethod

class ReportFormatter(ABC):
    @abstractmethod
    def format(self, results: list[dict]) -> str: ...

class TextFormatter(ReportFormatter):
    def format(self, results: list[dict]) -> str:
        return "\n".join(r["name"] for r in results)

ReportFormatter()   # TypeError: нельзя создать экземпляр абстрактного класса
```

**Какие проблемы решает.** Код зависит от контракта, а не от реализации. Если наследник забыл реализовать абстрактный метод, ошибка случится при создании объекта, а не в середине работы.

**Типичные ошибки:** абстракция «на будущее» с единственной реализацией (YAGNI); «дырявая» абстракция, которая заставляет знать детали реализации; слишком широкий абстрактный класс, который трудно реализовать честно.

## Дополнительные концепции

### `@property`

Вычисляемый атрибут или контролируемый доступ при обычном синтаксисе атрибута:

```python
class Temperature:
    def __init__(self, celsius: float) -> None:
        self.celsius = celsius            # проходит через setter, проверка срабатывает и здесь

    @property
    def celsius(self) -> float:
        return self._celsius

    @celsius.setter
    def celsius(self, value: float) -> None:
        if value < -273.15:
            raise ValueError("Ниже абсолютного нуля")
        self._celsius = value

    @property
    def fahrenheit(self) -> float:        # только чтение, вычисляется на лету
        return self.celsius * 9 / 5 + 32
```

### `@classmethod` и `@staticmethod`

- `@classmethod` получает класс (`cls`). Типичное применение — альтернативные конструкторы: `datetime.fromisoformat(...)`, `User.from_env()`. Корректно работает с наследниками: `cls(...)` создаст объект нужного подкласса.
- `@staticmethod` не получает ни `self`, ни `cls`. Это функция, которая по смыслу относится к классу. Часто её лучше сделать обычной функцией модуля.

```python
import os
from dataclasses import dataclass

@dataclass(frozen=True)
class User:
    username: str
    password: str

    @classmethod
    def from_env(cls, prefix: str = "TEST_USER") -> "User":
        return cls(os.environ[f"{prefix}_NAME"], os.environ[f"{prefix}_PASSWORD"])

    @staticmethod
    def is_valid_username(name: str) -> bool:
        return name.isalnum() and 3 <= len(name) <= 20
```

### Абстрактные классы (`ABC`) и `Protocol`

- `ABC` — номинальная типизация: класс подходит, если явно унаследован от абстрактного.
- `Protocol` (модуль `typing`) — структурная: класс подходит, если у него есть нужные методы, наследоваться не нужно. Проверяет статический анализатор (mypy, pyright, PyCharm). Протокол — формальная запись утиной типизации.

### Утиная типизация (duck typing)

«Если ходит как утка и крякает как утка — это утка». Python не проверяет тип при вызове, ему важно только наличие нужного метода. Всё, у чего есть `read()`, можно читать как файл; всё, у чего есть `send()`, подойдёт в `notify_all`. Плюс — гибкость. Минус — ошибки проявляются только при запуске, поэтому помогают аннотации типов, `Protocol` и проверка типов.

### Композиция и наследование

Совет из книги «банды четырёх»: предпочитайте композицию наследованию. При композиции объект содержит другие объекты и делегирует им работу:

```python
class Engine:
    def start(self) -> str:
        return "Двигатель запущен"

class Car:                      # машина ИМЕЕТ двигатель, а не ЯВЛЯЕТСЯ им
    def __init__(self, engine: Engine) -> None:
        self.engine = engine

    def start(self) -> str:
        return self.engine.start()
```

Так гибче: части можно подменять (электрический двигатель, подделка в тесте), и нет хрупких иерархий. В проекте страница имеет `FlashMessage` и не наследуется от него.

### Dependency Injection (внедрение зависимостей)

Объект получает зависимости снаружи, а не создаёт их сам:

```python
# Плохо: класс сам создаёт зависимость, в тесте её не подменить
class ReportService:
    def __init__(self) -> None:
        self.notifier = SlackNotifier()

# Хорошо: зависимость передают снаружи
class ReportService:
    def __init__(self, notifier: Notifier) -> None:
        self.notifier = notifier

service = ReportService(EmailNotifier())   # в тестах сюда передают подделку
```

Способы: через конструктор (основной), через параметр метода, через сеттер. В pytest внедрением зависимостей занимаются фикстуры: тест объявляет, что ему нужно (`login_page`, `api_request`), а pytest это создаёт. Специальный DI-контейнер в Python обычно не нужен: хватает параметров конструктора.

### Бонус: dataclasses

`@dataclass` сам пишет `__init__`, `__repr__` и `__eq__`. С `frozen=True` объект неизменяемый: так сделан `User` в `data/users.py`.

## Вопросы для самопроверки

1. Чем атрибут класса отличается от атрибута экземпляра? Приведите пример ошибки.
2. Что делает `super()` при множественном наследовании?
3. Как в Python сделать атрибут «только для чтения»?
4. Когда нужен `classmethod`, когда `staticmethod`, а когда обычная функция модуля?
5. Чем `ABC` отличается от `Protocol`?
6. Почему советуют предпочитать композицию наследованию? Пример из проекта.
7. Что такое Dependency Injection и как с ним связаны фикстуры pytest?
