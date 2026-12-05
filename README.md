# Лабораторная работа № 8. Экосистемы Python, их использование

**Студент:** Мешавкин Алексей (А. В.)
**Группа:** 220441
**Вариант:** 10
**Лабораторная работа:** № 8
**Дисциплина:** Методы и технологии программирования (часть 1)

## Задания варианта 10

| Пункт варианта | № в общем списке | Задание | Где реализовано |
|---|---|---|---|
| Средн.1 | 10 | Описать архитектуру MVC для приложения | `app/controller.py`, `app/view.py`, `app/service.py` |
| Средн.2 | 2 | Добавить зависимость `requests` | `app/api_client.py`, `requirements.txt` |
| Средн.3 | 8 | Написать простой модуль с CLI `argparse` | `app/cli.py` |
| Повыш.1 | 10 | Реализовать слой сервисов + слой данных | `app/service.py`, `app/repository.py`, `app/api_client.py` |
| Повыш.2 | 3 | Использовать шаблон Repository | `app/repository.py` |

## Что делает приложение

Небольшой конвертер валют с историей операций:

- курсы берутся из бесплатного API `https://api.frankfurter.app` через
  библиотеку `requests`;
- каждая конвертация сохраняется в JSON-файл `data/history.json`;
- история, список валют и очистка доступны из командной строки.

Для команд `convert` и `currencies` нужен доступ в интернет. Команды `history`
и `clear` работают локально.

## Архитектура MVC и слои

```text
CLI (argparse)
   │
   ▼
Controller  ──────────────►  View (консоль)
   │
   ▼
Service (бизнес-логика)
   │
   ├──────────────► ApiClient (requests) ──► внешний API
   │
   └──────────────► Repository (JSON-файл)
```

- **Model** — доменная модель `Conversion` (`app/models.py`), репозиторий
  истории и клиент API. Здесь нет вывода в консоль и разбора аргументов.
- **View** — `ConsoleView` (`app/view.py`). Только форматирует и печатает
  данные, ничего не вычисляет.
- **Controller** — `AppController` (`app/controller.py`). Принимает команду,
  вызывает сервис, обрабатывает ошибки и передаёт результат во View.
- **Service** — `CurrencyService` (`app/service.py`). Проверяет входные
  данные, получает курс, считает результат и сохраняет операцию.
- **Data layer** — `JsonConversionRepository` и `RateApiClient`
  (`app/repository.py`, `app/api_client.py`). Отвечают за хранение истории и
  за HTTP-запросы соответственно.

Такое разделение позволяет тестировать каждый слой отдельно: в тестах вместо
реального API и файла подставляются простые заглушки.

## Шаблон Repository

`ConversionRepository` — абстрактный класс с методами `add`, `list`, `clear`.
`JsonConversionRepository` — конкретная реализация, которая хранит историю в
JSON-файле и делает атомарную запись через временный файл. При повреждённом
файле репозиторий не падает, а возвращает пустую историю.

Благодаря интерфейсу сервис не знает, где именно хранятся данные: достаточно
передать другую реализацию `ConversionRepository`.

## Структура проекта

```text
lab8_var10/
├── app/
│   ├── models.py         # модель Conversion
│   ├── repository.py     # Repository + JSON-реализация
│   ├── api_client.py     # requests-клиент курсов валют
│   ├── service.py        # бизнес-логика
│   ├── view.py           # вывод в консоль
│   ├── controller.py     # контроллер MVC
│   └── cli.py            # argparse-интерфейс
├── tests/                # тесты pytest
├── main.py
├── pytest.ini
└── requirements.txt
```

## Установка

```bash
pip install -r requirements.txt
```

## Запуск

```bash
python main.py convert 100 USD EUR
python main.py history --limit 5
python main.py currencies
python main.py clear
```

Пример вывода:

```text
100.00 USD = 92.15 EUR (курс 0.921500)
```

## Тесты

```bash
pytest
```

или

```bash
python -m pytest
```

Тесты не обращаются к интернету: HTTP-клиент и репозиторий подменяются
заглушками, а JSON-репозиторий проверяется на временных файлах.

## Git

- основная ветка — `main`;
- ветка разработки — `develop`;
- релиз отмечен тегом `v1.0.0`.
