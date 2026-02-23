# Поисковик по офисным документам (FTI)

## Структура проекта

```
output/         # результаты: CSV, SQLite DB
storage/        # сгенерированные тестовые данные
src/
  crawler.py    # обход директорий, распаковка архивов
  extractor.py  # извлечение текста из документов
  database.py   # SQLite FTS5, импорт/поиск/экспорт
  generator.py  # генерация документов и архивов
main.py         # точка входа
```

## Системные зависимости

- `rar`
- `libreoffice`

## Запуск

```sh
uv run main.py
```

## Примеры использования

Поиск по ключевому слову «Аврора» — находится во всех форматах документов, включая вложенные архивы:

```
>> Generating file storage...
>> Generated 20 documents + archived
>> Crawling storage...
>> Crawling complete. Found documents: 33
>> Crawler CSV output saved: output/crawled_data.csv
>> Importing output/crawled_data.csv to database...
>> Imported rows: 33
>> Database: 33 documents total
   .doc: 7
   .docx: 6
   .pdf: 8
   .xls: 6
   .xlsx: 6
>> Exported database to CSV: output/db_export.csv
>> Interactive search (CTRL+C to exit)
   Search: Аврора
   Matches: 11
   - [.docx] File name: file_0_secret_project.docx  Path: storage/archive_documents.zip/file_0_secret_project.docx
   Snippet:
Проект >>>Аврора<<< — план развития нового продукта.
Цель: запуск MVP к третьему кварталу 2026 года.
Бюджет: 1 200 000 рублей. Команда: 8 человек.
Ключевые технологии: Python, PostgreSQL, Docker.
   - [.pdf] File name: file_0_secret_project.pdf  Path: storage/archive_documents.zip/file_0_secret_project.pdf
   Snippet:
Проект >>>Аврора<<< — план развития нового продукта.
Цель: запуск MVP к третьему кварталу 2026 года.
Бюджет: 1 200 000 рублей. Команда: 8 человек.
Ключевые технологии: Python, PostgreSQL, Docker.
   - [.doc] File name: file_0_secret_project.doc  Path: storage/archive_legacy.rar/file_0_secret_project.doc
   Snippet:
Проект >>>Аврора<<< — план развития нового продукта.
Цель: запуск MVP к третьему кварталу 2026 года.
Бюджет: 1 200 000 рублей. Команда: 8 человек.
Ключевые технологии: Python, PostgreSQL, Docker.

   - [.xls] File name: file_0_secret_project.xls  Path: storage/archive_spreadsheets.7z/file_0_secret_project.xls
   Snippet:
Проект >>>Аврора<<< — план развития нового продукта.
Цель: запуск MVP к третьему кварталу 2026 года.
Бюджет: 1 200 000 рублей. Команда: 8 человек.
Ключевые технологии: Python, PostgreSQL, Docker.
   - [.xlsx] File name: file_0_secret_project.xlsx  Path: storage/archive_spreadsheets.7z/file_0_secret_project.xlsx
   Snippet:
Проект >>>Аврора<<< — план развития нового продукта.
Цель: запуск MVP к третьему кварталу 2026 года.
Бюджет: 1 200 000 рублей. Команда: 8 человек.
Ключевые технологии: Python, PostgreSQL, Docker.
   - [.doc] File name: file_0_secret_project.doc  Path: storage/file_0_secret_project.doc
   Snippet:
Проект >>>Аврора<<< — план развития нового продукта.
Цель: запуск MVP к третьему кварталу 2026 года.
Бюджет: 1 200 000 рублей. Команда: 8 человек.
Ключевые технологии: Python, PostgreSQL, Docker.

   - [.docx] File name: file_0_secret_project.docx  Path: storage/file_0_secret_project.docx
   Snippet:
Проект >>>Аврора<<< — план развития нового продукта.
Цель: запуск MVP к третьему кварталу 2026 года.
Бюджет: 1 200 000 рублей. Команда: 8 человек.
Ключевые технологии: Python, PostgreSQL, Docker.
   - [.pdf] File name: file_0_secret_project.pdf  Path: storage/file_0_secret_project.pdf
   Snippet:
Проект >>>Аврора<<< — план развития нового продукта.
Цель: запуск MVP к третьему кварталу 2026 года.
Бюджет: 1 200 000 рублей. Команда: 8 человек.
Ключевые технологии: Python, PostgreSQL, Docker.
   - [.xls] File name: file_0_secret_project.xls  Path: storage/file_0_secret_project.xls
   Snippet:
Проект >>>Аврора<<< — план развития нового продукта.
Цель: запуск MVP к третьему кварталу 2026 года.
Бюджет: 1 200 000 рублей. Команда: 8 человек.
Ключевые технологии: Python, PostgreSQL, Docker.
   - [.xlsx] File name: file_0_secret_project.xlsx  Path: storage/file_0_secret_project.xlsx
   Snippet:
Проект >>>Аврора<<< — план развития нового продукта.
Цель: запуск MVP к третьему кварталу 2026 года.
Бюджет: 1 200 000 рублей. Команда: 8 человек.
Ключевые технологии: Python, PostgreSQL, Docker.
   - [.pdf] File name: file_0_secret_project.pdf  Path: storage/nested_archive.7z/inner_documents.zip/file_0_secret_project.pdf
   Snippet:
Проект >>>Аврора<<< — план развития нового продукта.
Цель: запуск MVP к третьему кварталу 2026 года.
Бюджет: 1 200 000 рублей. Команда: 8 человек.
Ключевые технологии: Python, PostgreSQL, Docker.
```

Поиск по началу слова — находит все слова с заданным префиксом (Команда, Команды, Командой):

```
   Search: Ком*
   Matches: 11
   - [.docx] File name: file_0_secret_project.docx  Path: storage/archive_documents.zip/file_0_secret_project.docx
   Snippet:
Проект Аврора — план развития нового продукта.
Цель: запуск MVP к третьему кварталу 2026 года.
Бюджет: 1 200 000 рублей. >>>Команда<<<: 8 человек.
Ключевые технологии: Python, PostgreSQL, Docker.
...
```

Поиск документов, где встречаются оба слова (не обязательно подряд):

```
Search: SQL Kubernetes
   Matches: 6
   - [.doc] File name: file_2_employee_list.doc  Path: storage/archive_legacy.rar/file_2_employee_list.doc
   Snippet:
Список сотрудников отдела разработки.
1. Иванов Алексей — ведущий разработчик, Python
2. Петрова Мария — аналитик данных, >>>SQL<<<
3. Сидоров Дмитрий — DevOps-инженер, >>>Kubernetes<<<
4. Козлова Анна — тестировщик, автотесты Selenium
...
```

Поиск точной фразы в кавычках — слова должны идти строго подряд:

```
Search: "обсуждение архитектуры"
   Matches: 5
   - [.doc] File name: file_3_meeting_notes.doc  Path: storage/file_3_meeting_notes.doc
   Snippet:
Протокол совещания от 15 января 2026.
Участники: Иванов, Петрова, Сидоров.
Повестка: >>>обсуждение архитектуры<<< микросервисов.
Решение: перейти на событийную модель с Kafka.
Срок реализации: 1 марта 2026.
...
```
