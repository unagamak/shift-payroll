# Учёт смен

[![CI](https://github.com/unagamak/shift-payroll/actions/workflows/ci.yml/badge.svg)](https://github.com/unagamak/shift-payroll/actions/workflows/ci.yml)

Небольшая программа для учёта рабочих смен: список сотрудников со ставкой, смены с отработанными
часами и расчёт выплат. Интерфейс на tkinter, логика и хранение данных - в `src/core.py`.

## Запуск

Нужен Python 3.10+ с tkinter (в Windows идёт вместе с Python, в Linux - пакет `python3-tk`).

```
python src/main.py
```

Порядок работы: добавить сотрудников, добавить смену по дате, отметить часы, нажать «Рассчитать».
Кнопки «Сохранить» и «Загрузить» пишут и читают состояние в JSON.

## Тесты

Тесты проверяют ядро и не требуют экрана.

```
python -m unittest discover -s tests -v
```

## Стиль

```
pip install -r requirements.txt
ruff check .
ruff format --check .
```

## Структура

```
src/core.py   модели, разбор значений, расчёт, сохранение в JSON
src/main.py   окна и виджеты
tests/        тесты ядра
```
