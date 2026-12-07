"""Запуск «Студенческого планера» как десктопного приложения (pywebview)."""
import os
import sys
import threading
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))

import uvicorn
import webview

from app.main import app  # noqa: E402

PORT = 8000
URL = f"http://127.0.0.1:{PORT}"


def run_server():
    uvicorn.run(app, host="127.0.0.1", port=PORT, log_level="warning")


def wait_for_server(timeout=15):
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            urllib.request.urlopen(URL, timeout=1)
            return True
        except Exception:
            time.sleep(0.2)
    return False


if __name__ == "__main__":
    # если сервер уже запущен — просто открываем окно
    try:
        urllib.request.urlopen(URL, timeout=1)
        already = True
    except Exception:
        already = False

    if not already:
        threading.Thread(target=run_server, daemon=True).start()
        wait_for_server()

    webview.create_window(
        "Студенческий планер",
        URL,
        width=780,
        height=840,
        min_size=(480, 640),
    )
    webview.start()
