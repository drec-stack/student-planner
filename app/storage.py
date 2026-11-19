# ЗАГЛУШКА: вместо PostgreSQL обычный список в памяти
_tasks = []


def list_tasks() -> list:
    return _tasks


def save(task: dict) -> dict:
    task["id"] = len(_tasks) + 1
    _tasks.append(task)
    return task
