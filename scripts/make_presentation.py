"""Генерация презентации к защите проекта «Студенческий планер».

Запуск:  venv/bin/python scripts/make_presentation.py
Результат: docs/Student_Planner_zashchita.pptx

Дизайн: тёплая «бумажная» светлая тема + тёмный титул, серифные заголовки,
схемы из фигур, моноширинные блоки кода, бейджи статусов.
"""
import re
from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "Student_Planner_zashchita.pptx"
SHOTS = ROOT / "docs" / "proverki" / "screenshots"

# ── Палитра ──
PAPER   = RGBColor(0xF7, 0xF6, 0xF2)
CARD    = RGBColor(0xFF, 0xFF, 0xFF)
INK     = RGBColor(0x1B, 0x1A, 0x17)
MUTED   = RGBColor(0x6E, 0x6A, 0x60)
FAINT   = RGBColor(0xA8, 0xA3, 0x96)
LINE    = RGBColor(0xE8, 0xE5, 0xDE)
ACCENT  = RGBColor(0x4F, 0x46, 0xE5)
ACCENT2 = RGBColor(0xA7, 0x8B, 0xFA)
ACC_SOFT= RGBColor(0xEE, 0xED, 0xFD)
DARK    = RGBColor(0x17, 0x15, 0x12)
DARK2   = RGBColor(0x22, 0x20, 0x1B)
CREAM   = RGBColor(0xF0, 0xEE, 0xE9)
OK      = RGBColor(0x04, 0x78, 0x57)
OK_SOFT = RGBColor(0xEC, 0xFD, 0xF5)
ERR     = RGBColor(0xDC, 0x26, 0x26)

SERIF = "Georgia"
SANS  = "Calibri"
MONO  = "Menlo"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
SW, SH = prs.slide_width, prs.slide_height
PAGE = [0]


def _set_font(run, name, size, bold=False, color=INK, italic=False):
    f = run.font
    f.name = name
    f.size = Pt(size)
    f.bold = bold
    f.italic = italic
    f.color.rgb = color
    # для кириллицы в Georgia/Calibri
    rPr = run._r.get_or_add_rPr()
    for tag in ("a:latin", "a:cs"):
        el = rPr.find(qn(tag))
        if el is None:
            el = rPr.makeelement(qn(tag), {})
            rPr.append(el)
        el.set("typeface", name)


def rect(s, x, y, w, h, fill, line=None, line_w=None, shape=MSO_SHAPE.RECTANGLE, radius=None):
    sh = s.shapes.add_shape(shape, x, y, w, h)
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(line_w or 1)
    sh.shadow.inherit = False
    if radius is not None and shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        try:
            sh.adjustments[0] = radius
        except Exception:
            pass
    return sh


def txt(s, x, y, w, h, lines, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    """lines: список (text, dict) или dict-списков."""
    tb = s.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    first = True
    for item in lines:
        if isinstance(item, str):
            item = {"t": item}
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment = item.get("align", align)
        p.space_after = Pt(item.get("space_after", 6))
        p.space_before = Pt(item.get("space_before", 0))
        p.line_spacing = item.get("line_spacing", 1.0)
        runs = item.get("runs") or [(item.get("t", ""), {})]
        for text, st in runs:
            r = p.add_run()
            r.text = text
            _set_font(r, st.get("font", SANS), st.get("size", 16),
                      st.get("bold", False), st.get("color", INK), st.get("italic", False))
    return tb


def slide(bg=PAPER):
    s = prs.slides.add_slide(BLANK)
    rect(s, 0, 0, SW, SH, bg)
    PAGE[0] += 1
    # футер
    txt(s, Inches(0.55), Inches(7.05), Inches(8), Inches(0.35),
        [{"t": "СТУДЕНЧЕСКИЙ ПЛАНЕР", "size": 10, "color": FAINT, "bold": True}])
    txt(s, Inches(12.3), Inches(7.05), Inches(0.55), Inches(0.35),
        [{"t": f"{PAGE[0]:02d}", "size": 10, "color": FAINT, "align": PP_ALIGN.RIGHT}])
    return s


def head(s, kicker, title, sub=None, dark=False):
    c_title = CREAM if dark else INK
    c_kick = ACCENT2 if dark else ACCENT
    c_sub = RGBColor(0xA8,0xA3,0x96) if dark else MUTED
    txt(s, Inches(0.55), Inches(0.5), Inches(12.2), Inches(0.3),
        [{"t": kicker.upper(), "size": 11, "bold": True, "color": c_kick}])
    txt(s, Inches(0.55), Inches(0.82), Inches(12.2), Inches(0.9),
        [{"t": title, "font": SERIF, "size": 30, "bold": False, "color": c_title}])
    rect(s, Inches(0.55), Inches(1.72), Inches(0.9), Pt(3.5), ACCENT if not dark else ACCENT2)
    if sub:
        txt(s, Inches(0.55), Inches(1.95), Inches(12.2), Inches(0.4),
            [{"t": sub, "size": 14, "color": c_sub}])
    return Inches(2.45) if sub else Inches(2.2)


def card(s, x, y, w, h, fill=CARD, line=LINE, radius=0.045):
    return rect(s, x, y, w, h, fill, line=line, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=radius)


def grad_fill(sh, stops, angle_deg=45):
    """Заменяет заливку фигуры на линейный градиент (a:gradFill)."""
    from pptx.oxml.ns import qn
    spPr = sh._element.find(qn('p:spPr'))
    solid = spPr.find(qn('a:solidFill'))
    idx = list(spPr).index(solid) if solid is not None else len(list(spPr))
    if solid is not None:
        spPr.remove(solid)
    pos = " ".join(
        f'<a:gs pos="{int(p*1000)}"><a:srgbClr val="{c}"/></a:gs>'
        for p, c in stops
    )
    grad_xml = (
        f'<a:gradFill xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
        f'<a:gsLst>{pos}</a:gsLst>'
        f'<a:lin ang="{int(angle_deg*60000)}" scaled="1"/>'
        f'</a:gradFill>'
    )
    from lxml import etree
    grad = etree.fromstring(grad_xml)
    spPr.insert(idx, grad)


def badge(s, x, y, w, text, fg, bg, size=11):
    sh = rect(s, x, y, w, Inches(0.32), bg, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5)
    tf = sh.text_frame
    tf.word_wrap = False
    tf.margin_left = tf.margin_right = Inches(0.08)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = text
    _set_font(r, SANS, size, True, fg)
    return sh


# ═══════════ 1. ТИТУЛ (светлый градиент) ═══════════
RED     = RGBColor(0xDC, 0x26, 0x26)
RED_SOFT= RGBColor(0xFB, 0xE9, 0xE7)
GRAY_T  = RGBColor(0xF0, 0xEF, 0xEC)

s = prs.slides.add_slide(BLANK)
bg1 = rect(s, 0, 0, SW, SH, PAPER)
grad_fill(bg1, [(0.0, "FFFFFF"), (0.55, "F4F3F0"), (1.0, "F8E4E1")], angle_deg=35)
# декоративные мягкие пятна
rect(s, Inches(9.9), Inches(-1.7), Inches(6), Inches(6), RED_SOFT, shape=MSO_SHAPE.OVAL)
rect(s, Inches(11.1), Inches(-0.8), Inches(5.4), Inches(5.4), GRAY_T, shape=MSO_SHAPE.OVAL)
rect(s, Inches(-1.5), Inches(5.8), Inches(4.6), Inches(4.6), RGBColor(0xF1,0xEE,0xEA), shape=MSO_SHAPE.OVAL)
# красная метка-логотип
mark = rect(s, Inches(0.55), Inches(0.6), Inches(0.62), Inches(0.62), RED, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.22)
txt(s, Inches(0.55), Inches(0.6), Inches(0.62), Inches(0.62),
    [{"t": "П", "font": SERIF, "size": 22, "bold": True, "color": RGBColor(0xFF,0xFF,0xFF), "align": PP_ALIGN.CENTER}],
    anchor=MSO_ANCHOR.MIDDLE)
txt(s, Inches(1.35), Inches(0.62), Inches(6), Inches(0.35),
    [{"t": "МДК.01.13 · УПРАВЛЕНИЕ ПРОГРАММНЫМИ ПРОЕКТАМИ", "size": 11, "bold": True, "color": MUTED}])
txt(s, Inches(0.55), Inches(2.6), Inches(11.5), Inches(2.2), [
    {"t": "Студенческий", "font": SERIF, "size": 62, "color": INK, "space_after": 0},
    {"t": "планер", "font": SERIF, "size": 62, "color": RED, "space_after": 0},
])
txt(s, Inches(0.55), Inches(4.85), Inches(10), Inches(0.8), [
    {"t": "Веб-сервис, который собирает учебные задачи и дедлайны в одном месте "
          "и подсказывает приоритет с помощью локальной языковой модели.",
     "size": 17, "color": MUTED, "line_spacing": 1.25},
])
rect(s, Inches(0.55), Inches(6.2), Inches(1.4), Pt(4), RED)
txt(s, Inches(0.55), Inches(6.42), Inches(12), Inches(0.9), [
    {"t": "Кошкин Артём — руководитель проекта, Backend, тестировщик      ·      "
          "Гайнутдинов Рузаль — Frontend, аналитик / технический писатель",
     "size": 14, "color": INK},
    {"t": "Защита проекта · декабрь 2026", "size": 12, "color": FAINT, "space_before": 4},
])
PAGE[0] += 1

# ═══════════ 2. ПРОБЛЕМА И ЦЕЛЬ ═══════════
s = slide()
y = head(s, "Проблема", "Задания тонут в заметках и чатах", "Почему вообще нужен этот сервис")
# большая цитата-проблема
q = card(s, Inches(0.55), y, Inches(12.25), Inches(1.55), fill=ACC_SOFT, line=None)
txt(s, Inches(0.95), y + Inches(0.35), Inches(11.6), Inches(0.9), [
    {"t": "«Записываю ДЗ в заметки и чат группы — часть дедлайнов узнаю "
          "от одногруппников. К концу недели половина работы не сделана.»",
     "font": SERIF, "size": 19, "italic": True, "color": INK, "line_spacing": 1.2},
])
# две карточки: пользователь / цель
c1 = card(s, Inches(0.55), Inches(4.35), Inches(5.95), Inches(2.35))
txt(s, Inches(0.95), Inches(4.6), Inches(5.2), Inches(1.9), [
    {"t": "ПОРТРЕТ", "size": 10, "bold": True, "color": ACCENT, "space_after": 8},
    {"t": "Александр, 20 лет, 4 курс IT", "font": SERIF, "size": 17, "color": INK, "space_after": 6},
    {"t": "Боль: дедлайны разбросаны по заметкам телефона и чатам, их легко пропустить, "
          "а универсальные таск-менеджеры перегружены для учёбы.", "size": 13, "color": MUTED, "line_spacing": 1.25},
])
c2 = card(s, Inches(6.8), Inches(4.35), Inches(5.95), Inches(2.35))
txt(s, Inches(7.2), Inches(4.6), Inches(5.2), Inches(1.9), [
    {"t": "ЦЕЛЬ", "size": 10, "bold": True, "color": ACCENT, "space_after": 8},
    {"t": "Один экран вместо десяти чатов", "font": SERIF, "size": 17, "color": INK, "space_after": 6},
    {"t": "Задача с предметом и датой → приоритет (подскажет ИИ) → обзор недели → "
          "отметка выполнения. Осваивается за 5 минут.", "size": 13, "color": MUTED, "line_spacing": 1.25},
])

# ═══════════ 3. АРХИТЕКТУРА — схема ═══════════
s = slide()
y = head(s, "Архитектура", "Как это работает", "От формы задачи до сохранённого результата")
# поток: 4 узла + стрелки
nodes = [
    ("ВХОД", "Название, предмет, дедлайн, приоритет — и кнопка «ИИ-приоритет»"),
    ("API", "FastAPI: проверка сессии, валидация дат и приоритета"),
    ("ХРАНИЛИЩЕ", "SQLite: users · sessions · tasks. Пароли — PBKDF2-хэши"),
    ("РЕЗУЛЬТАТ", "Список, «эта неделя», отметки — всё переживает перезапуск"),
]
x = Inches(0.55); w = Inches(2.85); gap = Inches(0.28); h = Inches(2.15)
for i, (t, d) in enumerate(nodes):
    card(s, x, y + Inches(0.35), w, h)
    txt(s, x + Inches(0.22), y + Inches(0.6), w - Inches(0.44), Inches(0.35),
        [{"t": f"{i+1}", "size": 13, "bold": True, "color": ACCENT2}])
    txt(s, x + Inches(0.22), y + Inches(0.95), w - Inches(0.44), Inches(0.6),
        [{"t": t, "font": SERIF, "size": 17, "color": INK, "space_after": 4}])
    txt(s, x + Inches(0.22), y + Inches(1.5), w - Inches(0.44), Inches(0.8),
        [{"t": d, "size": 11.5, "color": MUTED, "line_spacing": 1.2}])
    if i < 3:
        ar = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, x + w + Inches(0.02), y + Inches(1.15), gap, Inches(0.32))
        ar.fill.solid(); ar.fill.fore_color.rgb = ACCENT; ar.line.fill.background(); ar.shadow.inherit = False
    x += w + gap
# полоса ИИ
yy = y + Inches(2.85)
card(s, Inches(0.55), yy, Inches(12.25), Inches(1.5), fill=DARK2, line=None)
txt(s, Inches(0.95), yy + Inches(0.3), Inches(11.5), Inches(0.95), [
    {"runs": [
        ("Ollama · gemma3:4b   ", {"font": SERIF, "size": 16, "bold": True, "color": ACCENT2}),
        ("— кнопка «ИИ-приоритет» просит модель оценить задачу. "
         "Если модель недоступна, включается эвристика: дедлайн и слова «экзамен», «зачёт». "
         "Сервис не ломается — это проверено тестом ТС-10.",
         {"size": 13.5, "color": CREAM}),
    ], "line_spacing": 1.3},
])

# ═══════════ 4–5. ИНТЕРФЕЙС ═══════════
def ui_slide(title, sub, items):
    s = slide()
    y = head(s, "Интерфейс", title, sub)
    x = Inches(0.55); w = Inches(5.95)
    for fn, cap in items:
        path = SHOTS / fn
        if path.exists():
            pic = s.shapes.add_picture(str(path), x, y + Inches(0.15), width=w)
            fr2 = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x - Inches(0.06), y + Inches(0.09), w + Inches(0.12), pic.height + Inches(0.12))
            fr2.fill.solid(); fr2.fill.fore_color.rgb = CARD
            fr2.line.color.rgb = LINE; fr2.line.width = Pt(1)
            fr2.shadow.inherit = False
            fr2.adjustments[0] = 0.02
            fr2._element.addnext(pic._element)  # картинка поверх рамки
        txt(s, x, y + Inches(0.15) + Inches(3.35) + Inches(0.12), w, Inches(0.4),
            [{"t": cap, "size": 12.5, "color": MUTED, "align": PP_ALIGN.CENTER}])
        x += Inches(6.25)
    return s

ui_slide("Путь пользователя", "Вход → задача → неделя → выполнение",
         [("01_avtorizaciya.png", "Вход и регистрация"),
          ("02_glavnaya.png", "Форма задачи и «эта неделя»")])
ui_slide("Список и отметки", "Предмет, приоритет, дедлайн — всё в одной строке",
         [("03_zadachi.png", "Редактирование и удаление по наведению"),
          ("04_vypolneno.png", "Выполненное зачёркивается, счётчик живёт")])

# ═══════════ 6. ЛОГИКА КОДА ═══════════
s = slide()
y = head(s, "Код", "Три места, где живёт логика", "Показываем не весь проект — только ключевые решения")
blocks = [
    ("app/storage.py", "ДАННЫЕ", [
        "password_hash = pbkdf2$200000$<salt>$<hash>",
        "week_tasks(user_id)  →  пн–вс текущей недели",
        "user_id в каждой задаче — чужие не видны",
    ]),
    ("app/llm.py", "ИИ", [
        "httpx → Ollama /api/chat (gemma3:4b)",
        "парсим ответ → высокий / средний / низкий",
        "сбой → эвристика, source: heuristic",
    ]),
    ("app/main.py", "API", [
        "@app.get(\"/api/week\") — обзор недели",
        "PUT/DELETE /api/tasks/{id} — правка",
        "401 без cookie-сессии на всех /api/*",
    ]),
]
x = Inches(0.55); w = Inches(3.9); gap = Inches(0.28)
for i, (fn, tag, lines) in enumerate(blocks):
    top = y + Inches(0.15)
    dark = rect(s, x, top, w, Inches(3.6), DARK, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.04)
    txt(s, x + Inches(0.28), top + Inches(0.22), w - Inches(0.56), Inches(0.3),
        [{"t": fn, "font": MONO, "size": 12, "bold": True, "color": ACCENT2}])
    badge(s, x + w - Inches(1.15), top + Inches(0.2), Inches(0.95), tag, CREAM, ACCENT)
    body = "\n".join("  " + l for l in lines)
    tb = s.shapes.add_textbox(x + Inches(0.28), top + Inches(0.72), w - Inches(0.56), Inches(2.7))
    tf = tb.text_frame; tf.word_wrap = True
    for j, l in enumerate(lines):
        p = tf.paragraphs[0] if j == 0 else tf.add_paragraph()
        p.space_after = Pt(8)
        r = p.add_run(); r.text = "  " + l
        _set_font(r, MONO, 11.5, False, RGBColor(0xD8,0xD4,0xC8))
    x += w + gap
# пояснение связки UI→код
txt(s, Inches(0.55), y + Inches(3.95), Inches(12.2), Inches(0.6), [
    {"t": "Как это связано с интерфейсом:  ", "size": 13, "bold": True, "color": INK},
    {"t": "клик по галочке → POST /api/tasks/{id}/done → storage.update → задача "
          "перерисовывается зачёркнутой. Кнопка «ИИ-приоритет» → POST /api/suggest-priority → "
          "llm.suggest_priority → select приоритета.",
     "size": 13, "color": MUTED},
])

# ═══════════ 7. УСТАВ / ПАСПОРТ / ИТОГ ═══════════
s = slide()
y = head(s, "План и факт", "Устав, паспорт и итог", "Планировали — реализовали — чем подтверждаем")
rows = [
    ("Функция", "Планировали", "Реализовали", "Подтверждение"),
    ("Регистрация и вход", "Аккаунт, вход/выход, данные между сессиями",
     "Да — cookie-сессии, SQLite", "ТС-1…3 + скрин 01"),
    ("Задача", "Название, предмет, дедлайн, приоритет; правка и удаление",
     "Да — полный CRUD", "ТС-4,5,8,11"),
    ("Обзор недели", "Что сдать на текущей неделе",
     "Да — /api/week, пн–вс", "ТС-7 + скрин 02"),
    ("Выполнение", "Отметка выполненной",
     "Да — done/reopen", "ТС-9 + скрин 04"),
    ("Данные", "Надёжная БД", "SQLite planner.db — переживает рестарт", "проверка рестарта"),
    ("ИИ-подсказка", "Обращение к модели", "Ollama gemma3:4b + fallback", "ТС-10, ТС-13"),
    ("Напоминания, группы, мобильное", "«Хотелось бы», вне MVP", "Нет — ограничение", "устав, границы"),
]
tbl_shape = s.shapes.add_table(len(rows), 4, Inches(0.55), y + Inches(0.1), Inches(12.25), Inches(4.9))
tbl = tbl_shape.table
tbl.columns[0].width = Inches(2.9)
tbl.columns[1].width = Inches(3.9)
tbl.columns[2].width = Inches(3.0)
tbl.columns[3].width = Inches(2.45)
for ri, row in enumerate(rows):
    for ci, val in enumerate(row):
        cell = tbl.cell(ri, ci)
        cell.margin_left = Inches(0.1); cell.margin_right = Inches(0.1)
        cell.margin_top = Inches(0.05); cell.margin_bottom = Inches(0.05)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf = cell.text_frame; tf.word_wrap = True
        p = tf.paragraphs[0]
        r = p.add_run(); r.text = val
        _set_font(r, SANS, 11.5 if ri else 12.5, ri == 0 or ci == 2, CREAM if ri == 0 else INK)
        if ri == 0:
            cell.fill.solid(); cell.fill.fore_color.rgb = DARK
        else:
            cell.fill.solid()
            cell.fill.fore_color.rgb = CARD if ri % 2 else RGBColor(0xF4, 0xF3, 0xEF)
            if ci == 0:
                cell.fill.fore_color.rgb = ACC_SOFT

# ═══════════ 8. ТЕСТОВЫЙ СЦЕНАРИЙ ═══════════
s = slide()
y = head(s, "Проверка качества", "Тестовый сценарий", "Как проверяли: вход → действие → факт → статус")
# «дело» сценария
c = card(s, Inches(0.55), y + Inches(0.1), Inches(12.25), Inches(4.6), fill=CARD)
txt(s, Inches(0.95), y + Inches(0.42), Inches(11.5), Inches(0.4), [
    {"t": "ФТ-04 · Просмотр задач на текущую неделю", "font": SERIF, "size": 18, "color": INK},
])
txt(s, Inches(0.95), y + Inches(0.95), Inches(11.5), Inches(1.5), [
    {"t": "Исходные данные:  ", "size": 13.5, "bold": True, "color": INK},
    {"t": "«Сдать ДЗ по математике» — дедлайн 18.12 (внутри недели 14–20.12); "
          "«Эссе по истории» — 25.12 (вне недели).", "size": 13.5, "color": MUTED, "space_after": 10},
    {"t": "Действие:  ", "size": 13.5, "bold": True, "color": INK},
    {"t": "GET /api/week под сессией пользователя.", "size": 13.5, "color": MUTED, "space_after": 10},
    {"t": "Ожидание:  ", "size": 13.5, "bold": True, "color": INK},
    {"t": "в обзоре только задача на 18.12.", "size": 13.5, "color": MUTED, "space_after": 10},
])
# факт — тёмный блок
fx = rect(s, Inches(0.95), y + Inches(2.55), Inches(11.45), Inches(1.35), DARK2, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
txt(s, Inches(1.25), y + Inches(2.75), Inches(10.9), Inches(0.95), [
    {"runs": [
        ("Факт:  ", {"font": MONO, "size": 12, "bold": True, "color": ACCENT2}),
        ('{"week_start":"2026-12-14","week_end":"2026-12-20","tasks":[{"id":8,...}]}',
         {"font": MONO, "size": 11.5, "color": RGBColor(0xD8,0xD4,0xC8)}),
    ], "space_after": 4},
    {"t": "совпало с ожиданием", "size": 11, "color": RGBColor(0xA8,0xA3,0x96)},
])
badge(s, Inches(11.0), y + Inches(4.05), Inches(1.4), "ПРОЙДЕНО", OK, OK_SOFT)
txt(s, Inches(0.95), y + Inches(4.1), Inches(9.8), Inches(0.4), [
    {"t": "Всего прогнано 13 сценариев: регистрация, вход, CRUD, неделя, ИИ, отказ без авторизации. "
          "Полный отчёт — docs/testovye_scenarii_i_rezultaty.md.", "size": 12, "color": MUTED},
])

# ═══════════ 9. ГОТОВНОСТЬ ═══════════
s = slide()
y = head(s, "Итог", "Готовность проекта", "Что подтверждено — и что честно осталось")
c1 = card(s, Inches(0.55), y + Inches(0.1), Inches(5.95), Inches(4.5))
txt(s, Inches(0.95), y + Inches(0.4), Inches(5.2), Inches(0.4), [
    {"t": "ПОДТВЕРЖДЕНО", "size": 11, "bold": True, "color": OK, "space_after": 14},
])
done_items = [
    "Все функциональные требования устава проверены сценариями",
    "Данные в SQLite — переживают перезапуск сервера",
    "Пароли — только PBKDF2-хэши",
    "LLM подключена (gemma3:4b), есть устойчивый fallback",
    "Скриншоты и сырые ответы API сохранены",
]
txt(s, Inches(0.95), y + Inches(0.85), Inches(5.2), Inches(3.6), [
    {"runs": [("✓  ", {"color": OK, "bold": True}), (t, {"size": 13, "color": INK})],
     "space_after": 12} for t in done_items
])
c2 = card(s, Inches(6.8), y + Inches(0.1), Inches(5.95), Inches(4.5), fill=RGBColor(0xFB,0xFA,0xF7))
txt(s, Inches(7.2), y + Inches(0.4), Inches(5.2), Inches(0.4), [
    {"t": "ОГРАНИЧЕНИЯ", "size": 11, "bold": True, "color": ERR, "space_after": 14},
])
lim_items = [
    "Нет восстановления пароля и подтверждения email",
    "Недельный обзор — только текущая неделя",
    "Нет напоминаний и групповых задач (вне MVP)",
    "Десктопная сборка .app — лаунчер, пересборка не нужна",
    "Хостинг и 10 тестовых пользователей — следующий этап",
]
txt(s, Inches(7.2), y + Inches(0.85), Inches(5.2), Inches(3.6), [
    {"runs": [("—  ", {"color": ERR, "bold": True}), (t, {"size": 13, "color": MUTED})],
     "space_after": 12} for t in lim_items
])

# ═══════════ 10. ФИНАЛ (светлый градиент) ═══════════
s = prs.slides.add_slide(BLANK)
bg10 = rect(s, 0, 0, SW, SH, PAPER)
grad_fill(bg10, [(0.0, "FFFFFF"), (0.55, "F4F3F0"), (1.0, "F8E4E1")], angle_deg=145)
rect(s, Inches(9.9), Inches(-1.7), Inches(6), Inches(6), RED_SOFT, shape=MSO_SHAPE.OVAL)
rect(s, Inches(11.1), Inches(-0.8), Inches(5.4), Inches(5.4), GRAY_T, shape=MSO_SHAPE.OVAL)
rect(s, Inches(-1.5), Inches(5.8), Inches(4.6), Inches(4.6), RGBColor(0xF1,0xEE,0xEA), shape=MSO_SHAPE.OVAL)
txt(s, Inches(0.55), Inches(2.75), Inches(12), Inches(1.6), [
    {"t": "Спасибо за внимание", "font": SERIF, "size": 56, "color": INK},
])
txt(s, Inches(0.55), Inches(4.45), Inches(11), Inches(0.5), [
    {"t": "Вопросы?", "font": SERIF, "size": 28, "color": RED},
])
rect(s, Inches(0.57), Inches(5.35), Inches(1.1), Pt(4), RED)
txt(s, Inches(0.55), Inches(5.6), Inches(12), Inches(0.4), [
    {"t": "Студенческий планер · FastAPI + SQLite + Ollama · docs/Student_Planner_zashchita.pptx",
     "size": 12, "color": FAINT},
])
PAGE[0] += 1

prs.save(OUT)
print(f"saved: {OUT} ({PAGE[0]} slides)")
