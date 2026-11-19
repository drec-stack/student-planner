import httpx


def suggest_priority(title: str) -> dict:
    # ЗАГЛУШКА: потом здесь будет запрос к модели для подсказки приоритета
    return {"priority": "средний", "source": "stub"}


def ask_model(prompt: str) -> str:
    # Настоящий запрос к локальной модели через Ollama
    response = httpx.post(
        "http://localhost:11434/api/chat",
        json={
            "model": "gemma3:4b",
            "stream": False,
            "messages": [{"role": "user", "content": prompt}],
        },
        timeout=120,
    )
    response.raise_for_status()
    return response.json()["message"]["content"]
