# 8. SOLID

Пять принципов проектирования классов. Цель у них одна: код должно быть легко менять. Новое требование не должно ломать старое, а правка в одном месте — тянуть за собой правки в десяти других.

## S — Single Responsibility Principle (принцип единственной ответственности)

**Простыми словами.** У класса одна причина для изменения. Не «один метод», а одна зона ответственности, за которую отвечает одна группа людей или требований.

**Нарушение:**

```python
class Invoice:
    def __init__(self, items: list[tuple[str, float]]) -> None:
        self.items = items

    def total(self) -> float:                    # бизнес-правила (бухгалтерия)
        return sum(price for _, price in self.items)

    def to_html(self) -> str:                    # представление (дизайнеры)
        rows = "".join(f"<li>{name}: {price}</li>" for name, price in self.items)
        return f"<ul>{rows}</ul><p>Итого: {self.total()}</p>"

    def save(self, path: str) -> None:           # хранение (инфраструктура)
        with open(path, "w", encoding="utf-8") as file:
            file.write(self.to_html())
```

Поменяли вёрстку — трогаем класс с расчётами. Поменяли хранилище на базу данных — снова его же.

**Как правильно:**

```python
class Invoice:
    def __init__(self, items: list[tuple[str, float]]) -> None:
        self.items = items

    def total(self) -> float:
        return sum(price for _, price in self.items)


class InvoiceHtmlRenderer:
    def render(self, invoice: Invoice) -> str:
        rows = "".join(f"<li>{name}: {price}</li>" for name, price in invoice.items)
        return f"<ul>{rows}</ul><p>Итого: {invoice.total()}</p>"


class FileStorage:
    def save(self, path: str, content: str) -> None:
        with open(path, "w", encoding="utf-8") as file:
            file.write(content)
```

**Польза:** маленькие классы проще понимать и тестировать; изменения не расходятся по коду. **Ограничения:** если дробить слишком мелко, получится россыпь классов по одному методу. Критерий — причины изменений, а не количество строк.

## O — Open/Closed Principle (принцип открытости/закрытости)

**Простыми словами.** Класс открыт для расширения и закрыт для изменения: новое поведение добавляется новым кодом, а не правкой работающего.

**Нарушение:**

```python
def discount(customer_type: str, amount: float) -> float:
    if customer_type == "regular":
        return 0
    elif customer_type == "vip":
        return amount * 0.1
    elif customer_type == "employee":
        return amount * 0.3
    raise ValueError(customer_type)
```

Каждый новый тип клиента — правка функции и риск сломать старые ветки.

**Как правильно:**

```python
from typing import Protocol


class DiscountPolicy(Protocol):
    def discount(self, amount: float) -> float: ...


class NoDiscount:
    def discount(self, amount: float) -> float:
        return 0


class VipDiscount:
    def discount(self, amount: float) -> float:
        return amount * 0.1


class EmployeeDiscount:
    def discount(self, amount: float) -> float:
        return amount * 0.3


def price_with_discount(amount: float, policy: DiscountPolicy) -> float:
    return amount - policy.discount(amount)

# Новый тип клиента — новый класс. Существующий код не меняется.
```

**Польза:** старый проверенный код не трогаем, значит, не ломаем. **Ограничения:** точки расширения нужны там, где изменения действительно ожидаются. Три стабильные ветки `if` честнее, чем иерархия «на всякий случай».

## L — Liskov Substitution Principle (принцип подстановки Лисков)

**Простыми словами.** Наследник должен работать везде, где работает родитель, и не удивлять вызывающий код: не требовать больше, не обещать меньше, не бросать неожиданных исключений.

**Нарушение** — классический прямоугольник и квадрат:

```python
class Rectangle:
    def __init__(self, width: float, height: float) -> None:
        self.width = width
        self.height = height

    def set_width(self, width: float) -> None:
        self.width = width

    def area(self) -> float:
        return self.width * self.height


class Square(Rectangle):
    def __init__(self, side: float) -> None:
        super().__init__(side, side)

    def set_width(self, width: float) -> None:   # квадрат обязан менять обе стороны
        self.width = width
        self.height = width


def widen(rect: Rectangle) -> float:
    """Расчёт для прямоугольника: меняем ширину, высота остаётся прежней."""
    old_height = rect.height
    rect.set_width(10)
    return rect.area() / old_height      # ожидаем 10 — новую ширину


print(widen(Rectangle(2, 5)))   # 10.0
print(widen(Square(5)))         # 20.0 — сюрприз: у квадрата изменилась и высота
```

Код, написанный для прямоугольника («меняю ширину — высота прежняя»), с квадратом ведёт себя иначе. Математически квадрат — прямоугольник, но в программе с изменяемыми сторонами — нет.

Другие типичные нарушения: наследник бросает `NotImplementedError` в методе родителя; наследник игнорирует аргумент; наследник с кэшем отдаёт устаревшие данные, хотя родитель обещал свежие.

**Как правильно:** не связывать такие классы наследованием, а дать им общий минимальный интерфейс:

```python
from typing import Protocol


class Shape(Protocol):
    def area(self) -> float: ...


class Rectangle:
    def __init__(self, width: float, height: float) -> None:
        self.width, self.height = width, height

    def area(self) -> float:
        return self.width * self.height


class Square:
    def __init__(self, side: float) -> None:
        self.side = side

    def area(self) -> float:
        return self.side ** 2
```

**Польза:** полиморфизм работает без проверок типов и сюрпризов. **Ограничения:** принцип про поведение, а не про сигнатуры. Анализатор типов его не проверит, это ответственность автора и тестов.

## I — Interface Segregation Principle (принцип разделения интерфейсов)

**Простыми словами.** Клиент не должен зависеть от методов, которыми не пользуется. Лучше несколько узких интерфейсов, чем один толстый.

**Нарушение:**

```python
from abc import ABC, abstractmethod


class OfficeMachine(ABC):
    @abstractmethod
    def print_document(self, text: str) -> None: ...

    @abstractmethod
    def scan(self) -> str: ...

    @abstractmethod
    def fax(self, number: str, text: str) -> None: ...


class SimplePrinter(OfficeMachine):
    def print_document(self, text: str) -> None:
        print(text)

    def scan(self) -> str:
        raise NotImplementedError("Не умею сканировать")      # заставили реализовать

    def fax(self, number: str, text: str) -> None:
        raise NotImplementedError("Не умею отправлять факс")
```

**Как правильно:**

```python
from typing import Protocol


class Printer(Protocol):
    def print_document(self, text: str) -> None: ...


class Scanner(Protocol):
    def scan(self) -> str: ...


class SimplePrinter:                       # реализует только то, что умеет
    def print_document(self, text: str) -> None:
        print(text)


class MultiFunctionDevice:                 # подходит и как Printer, и как Scanner
    def print_document(self, text: str) -> None:
        print(text)

    def scan(self) -> str:
        return "скан"


def print_report(printer: Printer) -> None:   # просит только то, что использует
    printer.print_document("Отчёт")
```

**Польза:** нет «пустых» реализаций с `NotImplementedError`, меньше связей между частями кода. Видно, что именно нужно функции. **Ограничения:** интерфейс из одного метода на каждый чих — тоже перебор. Группируйте методы, которые всегда используются вместе.

## D — Dependency Inversion Principle (принцип инверсии зависимостей)

**Простыми словами.** Модули верхнего уровня (бизнес-логика) не зависят от модулей нижнего уровня (база данных, HTTP, файлы). И те и другие зависят от абстракций. Конкретную реализацию передают снаружи: это и есть Dependency Injection.

**Нарушение:**

```python
class PostgresOrderRepository:
    def save(self, order: dict) -> None:
        print("INSERT INTO orders ...")


class OrderService:
    def __init__(self) -> None:
        self.repository = PostgresOrderRepository()   # жёстко привязаны к Postgres

    def place(self, order: dict) -> None:
        self.repository.save(order)
```

Чтобы проверить `OrderService`, нужна настоящая база. Чтобы сменить хранилище, нужно править бизнес-логику.

**Как правильно:**

```python
from typing import Protocol


class OrderRepository(Protocol):
    def save(self, order: dict) -> None: ...


class OrderService:
    def __init__(self, repository: OrderRepository) -> None:
        self.repository = repository                  # знаем только абстракцию

    def place(self, order: dict) -> None:
        self.repository.save(order)


class InMemoryOrderRepository:                       # подделка для тестов
    def __init__(self) -> None:
        self.orders: list[dict] = []

    def save(self, order: dict) -> None:
        self.orders.append(order)


repository = InMemoryOrderRepository()
OrderService(repository).place({"id": 1})
assert repository.orders == [{"id": 1}]
```

**Польза:** бизнес-логику можно тестировать без базы и сети, а реализации менять без правки логики. **Ограничения:** абстракция над каждой мелочью усложняет код. Инвертируйте зависимости на границах системы: база, внешние API, файлы, время, случайность.

## Как SOLID связан с тестированием

- **D** делает код тестируемым: в конструктор передают подделку вместо базы или HTTP-клиента. В pytest это делают фикстуры.
- **S** даёт маленькие классы, которые легко проверить по отдельности.
- **O** снижает риск регрессий: новый код добавляется рядом, а не поверх старого.
- **L** и **I** позволяют подставлять в тесты простые реализации интерфейсов без «заглушек на всё».

Главное ограничение у всех пяти одно: это эвристики, а не законы. KISS («делай проще») и YAGNI («тебе это не понадобится») уравновешивают SOLID. Применяйте принцип, когда видите конкретную проблему, которую он решает.

## Вопросы для самопроверки

1. Как отличить «одну ответственность» от «одного метода»?
2. В какой момент цепочку `if/elif` стоит заменить классами по OCP, а в какой — оставить?
3. Почему квадрат, унаследованный от прямоугольника, нарушает LSP, хотя математически квадрат — прямоугольник?
4. Чем ISP связан с `NotImplementedError` в наследниках?
5. Чем Dependency Inversion отличается от Dependency Injection?
6. Найдите в этом проекте пример каждого принципа (подсказка: docs/06_pom.md).
