"""Обращение к локальной языковой модели через Ollama.

Модель задаётся переменной окружения OLLAMA_MODEL (по умолчанию gemma3:4b).
Если Ollama недоступна или ответ не распознан — используется эвристика
по ключевым словам и близости дедлайна, чтобы интерфейс не ломался.
"""
import os
import re

import httpx

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434/api/chat")
MODEL = os.environ.get("OLLAMA_MODEL", "gemma3:4b")
TIMEOUT = 120

PRIORITIES = ("высокий", "средний", "низкий")

_PROMPT = (
    "Ты помогаешь студенту расставить приоритет учебной задачи. "
    "Ответь ровно одним словом из трёх: высокий, средний или низкий.\n"
    "Задача: «{title}», предмет: «{subject}», дедлайн: {deadline}. "
    "Учти срочность дедлайна и важность предмета. Только одно слово."
)


def _ollama(prompt: str) -> str:
    response = httpx.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "stream": False,
            "messages": [{"role": "user", "content": prompt}],
        },
        timeout=TIMEOUT,
    )
    response.raise_for_status()
    return response.json()["message"]["content"]


def _parse_priority(text: str) -> str | None:
    text = text.lower()
    for p in PRIORITIES:
        if re.search(rf"\b{p}\b", text):
            return p
    return None


def _heuristic(title: str, subject: str, deadline: str) -> str:
    """Запасной вариант без модели: дедлайн + «горящие» слова."""
    from datetime import date

    urgent_words = ("экзамен", "зачёт", "зачет", "коллоквиум", "курсов", "диплом")
    text = f"{title} {subject}".lower()
    if any(w in text for w in urgent_words):
        return "высокий"
    try:
        days = (date.fromisoformat(deadline) - date.today()).days
    except ValueError:
        days = 7
    if days <= 1:
        return "высокий"
    if days <= 5:
        return "средний"
    return "низкий"


def suggest_priority(title: str, subject: str = "", deadline: str = "") -> dict:
    """Подсказка приоритета: сначала модель, при сбое — эвристика."""
    try:
        answer = _ollama(_PROMPT.format(title=title, subject=subject or "—", deadline=deadline or "—"))
        priority = _parse_priority(answer)
        if priority:
            return {"priority": priority, "source": f"model:{MODEL}", "raw": answer.strip()[:200]}
    except Exception:
        pass
    return {
        "priority": _heuristic(title, subject, deadline),
        "source": "heuristic",
    }


def ask_model(prompt: str) -> str:
    """Прямой запрос к модели (для проверки /api/model-check)."""
    return _ollama(prompt)
