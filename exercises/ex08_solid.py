"""Задание 8. ООП и SOLID. Теория: docs/07_oop.md, docs/08_solid.md

Ниже рабочий, но плохо спроектированный код: сервис отчётов о прогоне тестов.
Он собирает результаты, форматирует отчёт, сохраняет его в файл и рассылает уведомления.

1. Найдите нарушения каждого из пяти принципов SOLID. Выпишите их в комментарий
   в конце файла: принцип, где именно он нарушен, чем это плохо на практике.
2. Перепроектируйте код в новом файле exercises/ex08_solid_refactored.py:
   - отдельные классы для форматирования, сохранения и уведомлений;
   - новый формат отчёта добавляется новым классом, без правки существующих;
   - ReportService получает зависимости через конструктор (Dependency Injection);
   - ни один класс не обязан реализовывать методы, которые ему не нужны.
3. Докажите, что расширение работает: добавьте формат Markdown, не трогая остальные классы.
4. Внизу нового файла повторите пример из блока if __name__ == "__main__".
   Решите, нужен ли вам CachedReportService, и если нужен — как сделать его правильно.

Запуск: python exercises/ex08_solid.py
"""
import json
from abc import ABC, abstractmethod
from pathlib import Path


class Notifier(ABC):
    """Уведомления о результатах прогона."""

    @abstractmethod
    def send_email(self, text: str) -> None: ...

    @abstractmethod
    def send_slack(self, text: str) -> None: ...

    @abstractmethod
    def send_sms(self, text: str) -> None: ...


class SlackNotifier(Notifier):
    def send_email(self, text: str) -> None:
        raise NotImplementedError("Slack не умеет отправлять письма")

    def send_slack(self, text: str) -> None:
        print(f"[Slack] {text}")

    def send_sms(self, text: str) -> None:
        raise NotImplementedError("Slack не умеет отправлять SMS")


class ReportService:
    def __init__(self) -> None:
        self.results: list[dict] = []
        self.notifier = SlackNotifier()

    def add_result(self, name: str, passed: bool, duration: float) -> None:
        self.results.append({"name": name, "passed": passed, "duration": duration})

    def build(self, report_format: str) -> str:
        if report_format == "text":
            return "\n".join(
                f"{'PASS' if r['passed'] else 'FAIL'} {r['name']} ({r['duration']:.1f} с)"
                for r in self.results
            )
        elif report_format == "json":
            return json.dumps(self.results, ensure_ascii=False, indent=2)
        elif report_format == "html":
            rows = "".join(
                f"<tr><td>{r['name']}</td><td>{'PASS' if r['passed'] else 'FAIL'}</td></tr>"
                for r in self.results
            )
            return f"<table>{rows}</table>"
        raise ValueError(f"Неизвестный формат: {report_format}")

    def save(self, report_format: str, path: str) -> None:
        Path(path).write_text(self.build(report_format), encoding="utf-8")

    def notify(self, channel: str) -> None:
        failed = [r["name"] for r in self.results if not r["passed"]]
        text = f"Упало тестов: {len(failed)}" + (f" ({', '.join(failed)})" if failed else "")
        if channel == "slack":
            self.notifier.send_slack(text)
        elif channel == "email":
            self.notifier.send_email(text)
        else:
            raise ValueError(f"Неизвестный канал: {channel}")


class CachedReportService(ReportService):
    """Не пересобирает отчёт, если его уже собирали в этом формате."""

    def __init__(self) -> None:
        super().__init__()
        self._cache: dict[str, str] = {}

    def build(self, report_format: str) -> str:
        if report_format not in self._cache:
            self._cache[report_format] = super().build(report_format)
        return self._cache[report_format]


if __name__ == "__main__":
    service = ReportService()
    service.add_result("test_login", passed=True, duration=1.2)
    service.add_result("test_logout", passed=False, duration=0.8)
    print(service.build("text"))
    service.notify("slack")

    # Попробуйте сами: замените ReportService() на CachedReportService(),
    # вызовите build("text") после первого add_result и ещё раз после второго.
    # И вызовите service.notify("email"). Что пошло не так и какие принципы это нарушает?


# Найденные нарушения SOLID:
#
