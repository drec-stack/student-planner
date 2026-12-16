import os
import re
from datetime import date

from fastapi import FastAPI, Request, Response
from fastapi.responses import HTMLResponse, JSONResponse

from app import storage, llm

app = FastAPI(title="Студенческий планер")
SESSION_COOKIE = "planner_session"
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

storage.init_db()


def _user(request: Request):
    token = request.cookies.get(SESSION_COOKIE)
    return storage.get_session_user(token)


def _unauthorized():
    return JSONResponse({"error": "требуется вход"}, status_code=401)


async def _body(request: Request) -> dict:
    try:
        data = await request.json()
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


@app.get("/", response_class=HTMLResponse)
def index():
    with open(os.path.join(os.path.dirname(__file__), "templates", "index.html"), encoding="utf-8") as f:
        return f.read()


# ── Аутентификация ────────────────────────────────────────────────────

@app.post("/api/register")
async def register(request: Request, response: Response):
    data = await _body(request)
    email, password = str(data.get("email", "")).strip(), str(data.get("password", ""))
    if not EMAIL_RE.match(email):
        return JSONResponse({"error": "некорректный email"}, status_code=400)
    if len(password) < 6:
        return JSONResponse({"error": "пароль должен быть не короче 6 символов"}, status_code=400)
    user = storage.create_user(email, password)
    if user is None:
        return JSONResponse({"error": "пользователь с таким email уже существует"}, status_code=409)
    token = storage.create_session(user["id"])
    response.set_cookie(SESSION_COOKIE, token, httponly=True, samesite="lax", max_age=60 * 60 * 24 * 30)
    return {"user": user}


@app.post("/api/login")
async def login(request: Request, response: Response):
    data = await _body(request)
    user = storage.verify_user(str(data.get("email", "")), str(data.get("password", "")))
    if user is None:
        return JSONResponse({"error": "неверный email или пароль"}, status_code=401)
    token = storage.create_session(user["id"])
    response.set_cookie(SESSION_COOKIE, token, httponly=True, samesite="lax", max_age=60 * 60 * 24 * 30)
    return {"user": user}


@app.post("/api/logout")
def logout(request: Request, response: Response):
    storage.delete_session(request.cookies.get(SESSION_COOKIE))
    response.delete_cookie(SESSION_COOKIE)
    return {"ok": True}


@app.get("/api/me")
def me(request: Request):
    user = _user(request)
    return {"user": user} if user else {"user": None}


# ── Задачи ────────────────────────────────────────────────────────────

@app.get("/api/tasks")
def get_tasks(request: Request):
    user = _user(request)
    if not user:
        return _unauthorized()
    return storage.list_tasks(user["id"])


@app.get("/api/week")
def get_week(request: Request):
    """Задачи текущей недели (пн–вс) — недельный обзор."""
    user = _user(request)
    if not user:
        return _unauthorized()
    start, end = storage.week_range()
    return {"week_start": start, "week_end": end, "tasks": storage.week_tasks(user["id"])}


@app.post("/api/tasks")
async def add_task(request: Request):
    user = _user(request)
    if not user:
        return _unauthorized()
    data = await _body(request)
    title = str(data.get("title", "")).strip()
    deadline = str(data.get("deadline", "")).strip()
    priority = str(data.get("priority", "средний")).strip()
    subject = str(data.get("subject", "")).strip()
    if not title or not deadline:
        return JSONResponse({"error": "название и дедлайн обязательны"}, status_code=400)
    try:
        date.fromisoformat(deadline)
    except ValueError:
        return JSONResponse({"error": "некорректная дата дедлайна"}, status_code=400)
    if priority not in ("низкий", "средний", "высокий"):
        priority = "средний"
    task = storage.save(user["id"], {
        "title": title,
        "subject": subject,
        "deadline": deadline,
        "priority": priority,
        "done": False,
        "created": str(date.today()),
    })
    return task


@app.put("/api/tasks/{task_id}")
async def edit_task(task_id: int, request: Request):
    user = _user(request)
    if not user:
        return _unauthorized()
    data = await _body(request)
    fields = {k: data[k] for k in ("title", "subject", "deadline", "priority", "done") if k in data}
    if "title" in fields:
        fields["title"] = str(fields["title"]).strip()
        if not fields["title"]:
            return JSONResponse({"error": "название не может быть пустым"}, status_code=400)
    if "deadline" in fields:
        try:
            date.fromisoformat(str(fields["deadline"]))
        except ValueError:
            return JSONResponse({"error": "некорректная дата дедлайна"}, status_code=400)
    if "priority" in fields and fields["priority"] not in ("низкий", "средний", "высокий"):
        fields["priority"] = "средний"
    task = storage.update(user["id"], task_id, fields)
    if task is None:
        return JSONResponse({"error": "задача не найдена"}, status_code=404)
    return task


@app.post("/api/tasks/{task_id}/done")
def mark_done(task_id: int, request: Request):
    user = _user(request)
    if not user:
        return _unauthorized()
    task = storage.update(user["id"], task_id, {"done": True})
    if task is None:
        return JSONResponse({"error": "задача не найдена"}, status_code=404)
    return task


@app.post("/api/tasks/{task_id}/reopen")
def reopen_task(task_id: int, request: Request):
    user = _user(request)
    if not user:
        return _unauthorized()
    task = storage.update(user["id"], task_id, {"done": False})
    if task is None:
        return JSONResponse({"error": "задача не найдена"}, status_code=404)
    return task


@app.delete("/api/tasks/{task_id}")
def delete_task(task_id: int, request: Request):
    user = _user(request)
    if not user:
        return _unauthorized()
    if not storage.delete(user["id"], task_id):
        return JSONResponse({"error": "задача не найдена"}, status_code=404)
    return {"ok": True}


# ── ИИ и проверка модели ──────────────────────────────────────────────

@app.post("/api/suggest-priority")
async def suggest_priority(request: Request):
    data = await _body(request)
    return llm.suggest_priority(
        str(data.get("title", "")),
        str(data.get("subject", "")),
        str(data.get("deadline", "")),
    )


@app.get("/api/model-check")
def model_check():
    try:
        answer = llm.ask_model("Ответь одним словом: ты работаешь?")
        return {"model_answer": answer}
    except Exception as exc:
        return JSONResponse(
            {"error": f"модель недоступна: {exc}"}, status_code=503
        )
