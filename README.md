# Terminal Tracker (PyMonday)

![CI](https://github.com/IvanP1astun/Terminal_Tracker/actions/workflows/ci.yml/badge.svg)

Консольный трекер задач в стиле Kanban на чистом Python (без внешних зависимостей).

## Возможности

- регистрация и вход пользователей (пароли хранятся только в виде PBKDF2-хеша);
- доски с колонками To Do / In Progress / Review / Done;
- элементы на доске, перенос между колонками, комментарии, поиск;
- статистика по доскам;
- данные сохраняются в `pymonday_data.json`.

## Запуск

Нужен Python 3.9+.

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
python treker.py
```

При первом запуске создаётся демо-пользователь `demo@example.com` (пароль `demo123`) и демо-доска.

## Сборка exe (Windows)

```bash
pip install pyinstaller
pyinstaller treker.spec
```

Готовый файл появится в `dist/`. В репозитории бинарники не хранятся.

## Тесты

```bash
python -m unittest discover -v tests
```
