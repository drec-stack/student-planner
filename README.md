# Студенческий планер

Веб-приложение для планирования учебных задач: регистрация и вход,
создание задач с предметом, дедлайном и приоритетом, недельный обзор,
отметка выполнения, редактирование и удаление, ИИ-подсказка приоритета
через локальную модель Ollama.

Команда: Кошкин Артём (руководитель проекта, Backend, тестировщик),
Гайнутдинов Рузаль (Frontend, аналитик / технический писатель).

## Запуск

### Windows

Требования: Python 3.11+ (с python.org, при установке отметить
«Add python.exe to PATH») и Git для Windows.

```powershell
git clone https://github.com/drec-stack/student-planner.git
cd student-planner
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

Если `python` не находится — используйте лаунчер `py -3` вместо `python`.

Запуск в браузере:

```powershell
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Или десктопное окно (pywebview):

```powershell
pip install -r requirements-desktop.txt
python app/desktop.py
```

Остановить сервер — `Ctrl+C` в том же окне PowerShell.

### macOS / Linux

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Открыть: http://127.0.0.1:8000
Документация API: http://127.0.0.1:8000/docs

База данных — SQLite, файл `planner.db` создаётся автоматически при старте.
Путь можно переопределить переменной окружения `PLANNER_DB`.

## Модель

Нужна [Ollama](https://ollama.com) и модель gemma3:4b:

```bash
ollama pull gemma3:4b
```

Модель меняется через `OLLAMA_MODEL`, адрес сервера — через `OLLAMA_URL`.
Если Ollama недоступна, подсказка приоритета переключается на
эвристическую (`source: heuristic`).

## Хранение

- `app/storage.py` — SQLite: таблицы `users`, `sessions`, `tasks`.
- Пароли хранятся только как PBKDF2-хэши (200 000 итераций, случайная соль).
- Сессии — случайный токен в cookie `planner_session` (httpOnly, 30 дней).

## Эндпоинты

- POST /api/register          — регистрация (email, password)
- POST /api/login             — вход (email, password)
- POST /api/logout            — выход
- GET  /api/me                — текущий пользователь
- GET  /api/tasks             — список задач (нужен вход)
- GET  /api/week              — задачи текущей недели пн–вс (нужен вход)
- POST /api/tasks             — создать задачу (title, subject, deadline, priority)
- PUT  /api/tasks/{id}        — отредактировать задачу
- POST /api/tasks/{id}/done   — отметить выполненной
- POST /api/tasks/{id}/reopen — вернуть в работу
- DELETE /api/tasks/{id}      — удалить задачу
- POST /api/suggest-priority  — подсказка приоритета через LLM/эвристику
- GET  /api/model-check       — проверка связи с Ollama

## Десктопное приложение (macOS)

pip install -r requirements-desktop.txt
python app/desktop.py

Откроется отдельное окно приложения (pywebview) — сервер поднимается автоматически.

## Проверки

Тестовые сценарии и сырые ответы API: `docs/testovye_scenarii_i_rezultaty.md`,
`docs/proverki/`. Скриншоты: `docs/proverki/screenshots/`.
