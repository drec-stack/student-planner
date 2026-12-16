"""Хранение данных планера: SQLite вместо заглушки-списка в памяти.

Таблицы: users (аккаунты), sessions (сессии входа), tasks (задачи).
Пароли хранятся только в виде PBKDF2-хэша (см. НФТ-01 устава).
"""
import hashlib
import hmac
import os
import secrets
import sqlite3
from contextlib import contextmanager
from datetime import date, timedelta

DB_PATH = os.environ.get("PLANNER_DB", "planner.db")
PBKDF2_ITERATIONS = 200_000


@contextmanager
def _conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    with _conn() as c:
        c.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                created TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS sessions (
                token TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                created TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                title TEXT NOT NULL,
                subject TEXT NOT NULL DEFAULT '',
                deadline TEXT NOT NULL,
                priority TEXT NOT NULL DEFAULT 'средний',
                done INTEGER NOT NULL DEFAULT 0,
                created TEXT NOT NULL
            );
            """
        )


# ── Пользователи и сессии ─────────────────────────────────────────────

def _hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), bytes.fromhex(salt), PBKDF2_ITERATIONS
    )
    return f"pbkdf2${PBKDF2_ITERATIONS}${salt}${digest.hex()}"


def _verify_password(password: str, stored: str) -> bool:
    try:
        _, iters, salt, digest_hex = stored.split("$")
        digest = hashlib.pbkdf2_hmac(
            "sha256", password.encode(), bytes.fromhex(salt), int(iters)
        )
        return hmac.compare_digest(digest.hex(), digest_hex)
    except (ValueError, TypeError):
        return False


def create_user(email: str, password: str) -> dict | None:
    email = email.strip().lower()
    if not email or not password:
        return None
    with _conn() as c:
        try:
            cur = c.execute(
                "INSERT INTO users (email, password_hash, created) VALUES (?, ?, ?)",
                (email, _hash_password(password), str(date.today())),
            )
        except sqlite3.IntegrityError:
            return None
        return {"id": cur.lastrowid, "email": email}


def verify_user(email: str, password: str) -> dict | None:
    with _conn() as c:
        row = c.execute(
            "SELECT id, email, password_hash FROM users WHERE email = ?",
            (email.strip().lower(),),
        ).fetchone()
    if row and _verify_password(password, row["password_hash"]):
        return {"id": row["id"], "email": row["email"]}
    return None


def create_session(user_id: int) -> str:
    token = secrets.token_urlsafe(32)
    with _conn() as c:
        c.execute(
            "INSERT INTO sessions (token, user_id, created) VALUES (?, ?, ?)",
            (token, user_id, str(date.today())),
        )
    return token


def get_session_user(token: str | None) -> dict | None:
    if not token:
        return None
    with _conn() as c:
        row = c.execute(
            """SELECT u.id, u.email FROM sessions s
               JOIN users u ON u.id = s.user_id WHERE s.token = ?""",
            (token,),
        ).fetchone()
    return dict(row) if row else None


def delete_session(token: str | None):
    if token:
        with _conn() as c:
            c.execute("DELETE FROM sessions WHERE token = ?", (token,))


# ── Задачи ────────────────────────────────────────────────────────────

def _row_to_task(row) -> dict:
    return {
        "id": row["id"],
        "title": row["title"],
        "subject": row["subject"],
        "deadline": row["deadline"],
        "priority": row["priority"],
        "done": bool(row["done"]),
        "created": row["created"],
    }


def list_tasks(user_id: int) -> list:
    with _conn() as c:
        rows = c.execute(
            "SELECT * FROM tasks WHERE user_id = ? ORDER BY deadline, id",
            (user_id,),
        ).fetchall()
    return [_row_to_task(r) for r in rows]


def week_range() -> tuple[str, str]:
    """Понедельник–воскресенье текущей недели (ISO-даты)."""
    today = date.today()
    monday = today - timedelta(days=today.weekday())
    return str(monday), str(monday + timedelta(days=6))


def week_tasks(user_id: int) -> list:
    start, end = week_range()
    with _conn() as c:
        rows = c.execute(
            "SELECT * FROM tasks WHERE user_id = ? AND deadline BETWEEN ? AND ? ORDER BY deadline, id",
            (user_id, start, end),
        ).fetchall()
    return [_row_to_task(r) for r in rows]


def get_task(user_id: int, task_id: int) -> dict | None:
    with _conn() as c:
        row = c.execute(
            "SELECT * FROM tasks WHERE id = ? AND user_id = ?", (task_id, user_id)
        ).fetchone()
    return _row_to_task(row) if row else None


def save(user_id: int, task: dict) -> dict:
    with _conn() as c:
        cur = c.execute(
            """INSERT INTO tasks (user_id, title, subject, deadline, priority, done, created)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                user_id,
                task["title"],
                task.get("subject", ""),
                task["deadline"],
                task.get("priority", "средний"),
                1 if task.get("done") else 0,
                task.get("created", str(date.today())),
            ),
        )
        task["id"] = cur.lastrowid
    return task


def update(user_id: int, task_id: int, fields: dict) -> dict | None:
    allowed = {"title", "subject", "deadline", "priority", "done"}
    sets, values = [], []
    for key, value in fields.items():
        if key in allowed:
            sets.append(f"{key} = ?")
            values.append(1 if key == "done" and value else value)
    if not sets:
        return get_task(user_id, task_id)
    values += [task_id, user_id]
    with _conn() as c:
        cur = c.execute(
            f"UPDATE tasks SET {', '.join(sets)} WHERE id = ? AND user_id = ?",
            values,
        )
    return get_task(user_id, task_id) if cur.rowcount else None


def delete(user_id: int, task_id: int) -> bool:
    with _conn() as c:
        cur = c.execute(
            "DELETE FROM tasks WHERE id = ? AND user_id = ?", (task_id, user_id)
        )
    return cur.rowcount > 0
