from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse
from datetime import date

from app import storage, llm

app = FastAPI(title="Студенческий планер")


@app.get("/", response_class=HTMLResponse)
def index():
    with open("app/templates/index.html", encoding="utf-8") as f:
        return f.read()


@app.get("/api/tasks")
def get_tasks():
    # ФТ: просмотр общего списка задач
    return storage.list_tasks()


@app.post("/api/tasks")
def add_task(
    title: str = Form(...),
    deadline: str = Form(...),
    priority: str = Form(...),
):
    # ФТ-02: создание задачи с названием, дедлайном и приоритетом
    task = {
        "title": title,
        "deadline": deadline,
        "priority": priority,
        "done": False,
        "created": str(date.today()),
    }
    return storage.save(task)


@app.post("/api/tasks/{task_id}/done")
def mark_done(task_id: int):
    # ФТ-03: отметка задачи выполненной
    for task in storage.list_tasks():
        if task["id"] == task_id:
            task["done"] = True
            return task
    return {"error": "задача не найдена"}


@app.get("/api/model-check")
def model_check():
    answer = llm.ask_model("Ответь одним словом: ты работаешь?")
    return {"model_answer": answer}
