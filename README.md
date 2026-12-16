# Студенческий планер

Веб-приложение для планирования учебных задач: регистрация и вход,
создание задач с предметом, дедлайном и приоритетом, недельный обзор,
отметка выполнения, редактирование и удаление, ИИ-подсказка приоритета
через локальную модель Ollama.

Команда: Кошкин Артём (руководитель проекта, Backend, тестировщик),
Гайнутдинов Рузаль (Frontend, аналитик / технический писатель).

## Запуск

python -m venv venv
source venv/bin/activate      # macOS/Linux
pip install -r requirements.txt
ollama pull gemma3:4b         # модель для ИИ-подсказки приоритета
uvicorn app.main:app --reload

Открыть: http://127.0.0.1:8000
Документация API: http://127.0.0.1:8000/docs

База данных — SQLite, файл `planner.db` создаётся автоматически при старте.
Путь можно переопределить переменной окружения `PLANNER_DB`.

## Модель

Нужна Ollama и модель gemma3:4b (меняется через `OLLAMA_MODEL`,
адрес сервера — через `OLLAMA_URL`). Если Ollama недоступна,
подсказка приоритета переключается на эвристическую (`source: heuristic`).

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
