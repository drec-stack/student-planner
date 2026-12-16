"""Генерация презентации к защите проекта «Студенческий планер».

Запуск:  venv/bin/python scripts/make_presentation.py
Результат: docs/Student_Planner_zashchita.pptx
"""
from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "Student_Planner_zashchita.pptx"
SHOTS = ROOT / "docs" / "proverki" / "screenshots"

ACCENT = RGBColor(0x4F, 0x46, 0xE5)
ACCENT_DARK = RGBColor(0x33, 0x33, 0xA8)
INK = RGBColor(0x10, 0x18, 0x28)
MUTED = RGBColor(0x66, 0x70, 0x85)
BG = RGBColor(0xF6, 0xF7, 0xF9)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
OK = RGBColor(0x06, 0x76, 0x47)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
SW, SH = prs.slide_width, prs.slide_height


def slide():
    s = prs.slides.add_slide(BLANK)
    bg = s.shapes.add_shape(1, 0, 0, SW, SH)  # rectangle
    bg.fill.solid()
    bg.fill.fore_color.rgb = BG
    bg.line.fill.background()
    bg.shadow.inherit = False
    return s


def box(s, x, y, w, h):
    tb = s.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    return tf


def para(tf, text, size=18, bold=False, color=INK, first=False, align=PP_ALIGN.LEFT,
         space_after=6, bullet=False, italic=False):
    p = tf.paragraphs[0] if first and not tf.paragraphs[0].runs else tf.add_paragraph()
    p.alignment = align
    p.space_after = Pt(space_after)
    if bullet:
        text = "•  " + text
    r = p.add_run()
    r.text = text
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    r.font.name = "Calibri"
    return p


def title(s, text, sub=None):
    tf = box(s, Inches(0.7), Inches(0.45), Inches(12), Inches(1.1))
    para(tf, text, size=32, bold=True, color=INK, first=True)
    if sub:
        para(tf, sub, size=15, color=MUTED)
    line = s.shapes.add_shape(1, Inches(0.7), Inches(1.55), Inches(1.2), Pt(4))
    line.fill.solid()
    line.fill.fore_color.rgb = ACCENT
    line.line.fill.background()
    line.shadow.inherit = False
    return s


def card(s, x, y, w, h, heading=None):
    sh = s.shapes.add_shape(1, x, y, w, h)  # rounded rect = 5? use 1 rect fine
    sh.fill.solid()
    sh.fill.fore_color.rgb = WHITE
    sh.line.color.rgb = RGBColor(0xE4, 0xE7, 0xEC)
    sh.shadow.inherit = False
    if heading:
        tf = sh.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(0.25)
        tf.margin_top = Inches(0.18)
        para(tf, heading, size=15, bold=True, color=ACCENT_DARK, first=True)
    return sh


# ── 1. Титул ──────────────────────────────────────────────────────────
s = slide()
tf = box(s, Inches(0.9), Inches(2.1), Inches(11.5), Inches(3))
para(tf, "Студенческий планер", size=48, bold=True, first=True)
para(tf, "Веб-сервис для планирования учебных задач студентов", size=22, color=MUTED, space_after=26)
para(tf, "Команда: Кошкин Артём — руководитель проекта, Backend, тестировщик", size=17, color=INK)
para(tf, "         Гайнутдинов Рузаль — Frontend, аналитик / технический писатель", size=17, color=INK)
para(tf, "Защита проекта · МДК.01.13 · декабрь 2026", size=15, color=MUTED, italic=True)

# ── 2. Пользователь, проблема, цель ──────────────────────────────────
s = slide()
title(s, "Пользователь, проблема и цель", "Кому нужен сервис и какую боль он снимает")
c1 = card(s, Inches(0.7), Inches(2.0), Inches(5.9), Inches(2.4), "Портрет пользователя")
tf = c1.text_frame
para(tf, "Александр, 20 лет, студент 4 курса IT-специальности", size=16, bold=True)
para(tf, "Сегодня: задания в заметках телефона и чатах группы — дедлайны узнаёт от одногруппников, часть работы остаётся несделанной", size=15, color=MUTED)
c2 = card(s, Inches(6.75), Inches(2.0), Inches(5.9), Inches(2.4), "Проблема → решение")
tf = c2.text_frame
para(tf, "Учебные задачи разбросаны по заметкам и чатам, их легко пропустить", size=15)
para(tf, "Планер собирает задачи и дедлайны в одном месте, показывает, что горит на этой неделе", size=15, bold=True, color=ACCENT_DARK)
c3 = card(s, Inches(0.7), Inches(4.6), Inches(11.95), Inches(2.2), "Цель проекта")
tf = c3.text_frame
para(tf, "Дать студенту 1–4 курсов инструмент, который осваивается за 5 минут и открывается каждый день:", size=16)
para(tf, "задачи с предметом и дедлайном → приоритет (в т.ч. с помощью локальной ИИ-модели) → недельный обзор → отметка выполнения", size=16, bold=True, color=ACCENT_DARK)

# ── 3. Как работает проект ────────────────────────────────────────────
s = slide()
title(s, "Как работает проект", "Путь данных: вход → обработка → результат")
steps = [
    ("Вход", "Форма задачи: название, предмет, дедлайн, приоритет. При необходимости — кнопка «ИИ-приоритет»"),
    ("Обработка", "FastAPI-эндпоинты → проверки (вход, даты, приоритет) → SQLite (users, sessions, tasks)"),
    ("ИИ", "llm.py → Ollama gemma3:4b; при сбое — эвристика по ключевым словам и близости дедлайна"),
    ("Результат", "Список задач, карточка «Эта неделя», отметки выполнения — всё сохраняется в planner.db"),
]
y = Inches(2.0)
for i, (h, t) in enumerate(steps):
    c = card(s, Inches(0.7), y, Inches(11.95), Inches(1.05))
    tf = c.text_frame
    tf.margin_left = Inches(0.25)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    r = p.add_run(); r.text = f"{i+1}.  {h}  —  "; r.font.size = Pt(16); r.font.bold = True; r.font.color.rgb = ACCENT_DARK
    r2 = p.add_run(); r2.text = t; r2.font.size = Pt(15); r2.font.color.rgb = INK
    y += Inches(1.22)

def shots_slide(title_text, sub, shots):
    s = slide()
    title(s, title_text, sub)
    x = Inches(0.7)
    for fn, cap in shots:
        path = SHOTS / fn
        if path.exists():
            s.shapes.add_picture(str(path), x, Inches(1.95), width=Inches(5.95))
        tf = box(s, x, Inches(5.5), Inches(5.95), Inches(0.5))
        para(tf, cap, size=14, color=MUTED, align=PP_ALIGN.CENTER, first=True)
        x += Inches(6.15)
    return s


shots_slide(
    "Пользовательский интерфейс",
    "Шаг 1–2 сценария: вход/регистрация → создание задачи",
    [
        ("01_avtorizaciya.png", "Вход и регистрация"),
        ("02_glavnaya.png", "Форма задачи + карточка «Эта неделя»"),
    ],
)
shots_slide(
    "Пользовательский интерфейс",
    "Шаг 3–4 сценария: список задач → отметка выполнения",
    [
        ("03_zadachi.png", "Все задачи: предмет, приоритет, дедлайн, редактирование"),
        ("04_vypolneno.png", "Выполненная задача зачёркнута, счётчик обновлён"),
    ],
)

# ── 5. Логика кода ────────────────────────────────────────────────────
s = slide()
title(s, "Логика кода", "Ключевые участки: данные, ИИ, API")
code_cards = [
    ("storage.py — данные", [
        "SQLite вместо заглушки-списка: users, sessions, tasks",
        "Пароли — PBKDF2-хэш (200k итераций, соль), не открытый текст",
        "Сессии — случайный токен в httpOnly-cookie",
    ]),
    ("llm.py — обращение к ИИ", [
        "Запрос к Ollama /api/chat (модель gemma3:4b)",
        "Парсинг ответа → один из приоритетов",
        "При сбое — эвристика: дедлайн ≤1 дн → высокий, слова «экзамен/зачёт» → высокий",
    ]),
    ("main.py — API", [
        "Каждый эндпоинт проверяет сессию → user_id",
        "Задачи привязаны к пользователю: чужие id не видны",
        "PUT/DELETE /api/tasks/{id} — редактирование и удаление",
    ]),
]
x = Inches(0.7)
for h, lines in code_cards:
    c = card(s, x, Inches(2.0), Inches(3.9), Inches(4.6), h)
    tf = c.text_frame
    for i, t in enumerate(lines):
        para(tf, t, size=14, color=INK if i == 0 else MUTED, first=(i == 0), space_after=10)
    x += Inches(4.1)

# ── 6. Устав / паспорт / итог ─────────────────────────────────────────
s = slide()
title(s, "Устав, паспорт и итог", "Планировали — реализовали — чем подтверждаем")
rows = [
    ("Функция", "План (устав/паспорт)", "Реализовано", "Подтверждение"),
    ("Регистрация и вход", "Аккаунт, вход/выход, данные между сессиями", "Да: /api/register, /api/login, cookie-сессии, SQLite", "ТС-1…ТС-3, скриншот 01"),
    ("Задача: название, предмет, дедлайн, приоритет", "Создание, редактирование, удаление", "Да: CRUD + форма с предметом", "ТС-4, ТС-5, ТС-8, ТС-11"),
    ("Список и недельный обзор", "Все задачи + что сдать на этой неделе", "Да: /api/tasks + /api/week (пн–вс)", "ТС-6, ТС-7, скриншот 02"),
    ("Отметка выполнения", "Задача уходит из активных", "Да: done/reopen, зачёркивание в UI", "ТС-9, скриншот 04"),
    ("Хранение данных", "Надёжная БД, данные не теряются", "SQLite planner.db — переживает перезапуск", "проверка перезапуска"),
    ("ИИ-подсказка приоритета", "Обращение к модели (архитектура)", "Да: Ollama gemma3:4b + fallback-эвристика", "ТС-10, /api/model-check"),
    ("Напоминания, группы, мобильное приложение", "«Хотелось бы», вне MVP", "Нет — зафиксировано как ограничение", "устав, границы проекта"),
]
tbl_shape = s.shapes.add_table(len(rows), 4, Inches(0.55), Inches(1.85), Inches(12.25), Inches(5.3))
tbl = tbl_shape.table
tbl.columns[0].width = Inches(3.3)
tbl.columns[1].width = Inches(3.6)
tbl.columns[2].width = Inches(3.5)
tbl.columns[3].width = Inches(1.85)
for ri, row in enumerate(rows):
    for ci, val in enumerate(row):
        cell = tbl.cell(ri, ci)
        cell.margin_left = Inches(0.08); cell.margin_right = Inches(0.08)
        cell.margin_top = Inches(0.03); cell.margin_bottom = Inches(0.03)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf = cell.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        r = p.add_run(); r.text = val
        r.font.size = Pt(12 if ri else 13)
        r.font.bold = (ri == 0)
        r.font.color.rgb = WHITE if ri == 0 else INK
        r.font.name = "Calibri"
        if ri == 0:
            cell.fill.solid(); cell.fill.fore_color.rgb = ACCENT_DARK
        else:
            cell.fill.solid()
            cell.fill.fore_color.rgb = WHITE if ri % 2 else RGBColor(0xF2, 0xF4, 0xF7)

# ── 7. Тестовый сценарий ──────────────────────────────────────────────
s = slide()
title(s, "Тестовый сценарий и результат", "Пример: ФТ-04 — просмотр задач на текущую неделю")
tf = box(s, Inches(0.7), Inches(1.9), Inches(12), Inches(1.0))
para(tf, "Входные данные: задачи «ДЗ по математике» (дедлайн 18.12 — внутри недели 14–20.12) и «Эссе по истории» (25.12 — вне недели).", size=16, first=True)
para(tf, "Действие: GET /api/week под сессией пользователя. Ожидание: в обзоре только задача на 18.12.", size=16)
c = card(s, Inches(0.7), Inches(3.1), Inches(12), Inches(2.0), "Фактический результат — Пройдено")
tf = c.text_frame
para(tf, '{"week_start":"2026-12-14","week_end":"2026-12-20","tasks":[{"id":8,"title":"Сдать ДЗ по математике",...}]}', size=14, color=MUTED)
para(tf, "Полный прогон: 13 тестовых сценариев (регистрация, вход, CRUD, неделя, ИИ, отказ без авторизации) — docs/testovye_scenarii_i_rezultaty.md + docs/proverki/", size=14, bold=True, color=ACCENT_DARK)
para(tf, "Скриншоты и сырые ответы API сохранены — это результаты проверок, а не живой запуск.", size=13, color=MUTED, italic=True)

# ── 8. Готовность ─────────────────────────────────────────────────────
s = slide()
title(s, "Вывод о готовности", "Что подтверждено и что осталось")
c1 = card(s, Inches(0.7), Inches(2.0), Inches(5.9), Inches(4.4), "Выполнено и проверено")
tf = c1.text_frame
for t in [
    "Все функциональные требования устава покрыты и проверены сценариями",
    "Данные в SQLite — сохраняются между сессиями и перезапусками",
    "Пароли — только хэши PBKDF2 (НФТ-01)",
    "Обращение к LLM реализовано; есть устойчивый fallback",
    "Интерфейс: вход, форма, неделя, список, редактирование, удаление",
]:
    para(tf, t, size=15, space_after=12)
c2 = card(s, Inches(6.75), Inches(2.0), Inches(5.9), Inches(4.4), "Ограничения и дальнейшая работа")
tf = c2.text_frame
for t in [
    "Нет восстановления пароля и подтверждения email",
    "Недельный обзор — только текущая неделя",
    "Нет напоминаний и групповых задач (вне MVP)",
    "Десктопная сборка .app собрана до последних изменений — пересобрать",
    "Хостинг и развёртывание для 10 тестовых пользователей — впереди",
]:
    para(tf, t, size=15, space_after=12)

# ── 9. Финал ──────────────────────────────────────────────────────────
s = slide()
tf = box(s, Inches(0.9), Inches(2.9), Inches(11.5), Inches(2))
para(tf, "Спасибо за внимание!", size=44, bold=True, first=True)
para(tf, "Вопросы?", size=24, color=MUTED)

prs.save(OUT)
print(f"saved: {OUT}")
