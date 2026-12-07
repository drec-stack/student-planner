# Студенческий планер

Веб-приложение для планирования учебных задач: создание задач
с дедлайном и приоритетом, просмотр списка, отметка выполнения.

Команда: Кошкин Артём (руководитель проекта, Backend, тестировщик),
Гайнутдинов Рузаль (Frontend, аналитик / технический писатель).

## Запуск

python -m venv venv
venv\Scripts\activate   # Windows
source venv/bin/activate      # macOS/Linux
pip install -r requirements.txt
uvicorn app.main:app --reload

Открыть: http://127.0.0.1:8000
Документация API: http://127.0.0.1:8000/docs

## Модель

Нужна Ollama и модель gemma3:4b: ollama pull gemma3:4b

## Что пока заглушки

- storage.py: вместо PostgreSQL список в памяти
- llm.py, suggest_priority: подсказка приоритета моделью

## Эндпоинты

- GET  /api/tasks            — список задач
- POST /api/tasks            — создать задачу (title, deadline, priority)
- POST /api/tasks/{id}/done  — отметить выполненной
- GET  /api/model-check      — проверка запроса к Ollama

## Десктопное приложение (macOS)

pip install -r requirements-desktop.txt
python app/desktop.py

Откроется отдельное окно приложения (pywebview) — сервер поднимается автоматически.
