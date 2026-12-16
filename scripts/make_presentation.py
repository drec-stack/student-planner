"""Генерация презентации к защите проекта «Студенческий планер».

Запуск:  venv/bin/python scripts/make_presentation.py
Результат: docs/Student_Planner_zashchita.pptx

Дизайн: светлая «редакторская» колода — белый/серый фон, красный как
единственный акцент, крупная серифная типографика, номера слайдов,
тонкие линейки, моноширинные блоки кода, бейджи статусов.
"""
from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from lxml import etree

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "Student_Planner_zashchita.pptx"
SHOTS = ROOT / "docs" / "proverki" / "screenshots"

# ── Палитра: белый · серый · красный ──
WHITE   = RGBColor(0xFF, 0xFF, 0xFF)
PAPER   = RGBColor(0xFA, 0xFA, 0xF8)
GREY_P  = RGBColor(0xEF, 0xEF, 0xEC)
GREY_M  = RGBColor(0xD9, 0xD9, 0xD4)
GREY_D  = RGBColor(0x8A, 0x8A, 0x84)
INK     = RGBColor(0x16, 0x16, 0x14)
MUTED   = RGBColor(0x5C, 0x5C, 0x56)
FAINT   = RGBColor(0xA3, 0xA3, 0x9C)
RED     = RGBColor(0xD9, 0x23, 0x2E)
RED_DK  = RGBColor(0xB0, 0x18, 0x24)
RED_SOFT= RGBColor(0xFB, 0xEC, 0xEC)
RED_PALE= RGBColor(0xFD, 0xF4, 0xF4)
DARK    = RGBColor(0x1A, 0x1A, 0x18)
OK      = RGBColor(0x1E, 0x7B, 0x4F)
OK_SOFT = RGBColor(0xE8, 0xF5, 0xEE)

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


def grad_fill(sh, stops, angle_deg=45):
    """Линейный градиент на фигуре через a:gradFill."""
    spPr = sh._element.find(qn('p:spPr'))
    solid = spPr.find(qn('a:solidFill'))
    idx = list(spPr).index(solid) if solid is not None else len(list(spPr))
    if solid is not None:
        spPr.remove(solid)
    pos = " ".join(
        f'<a:gs pos="{int(p*1000)}"><a:srgbClr val="{c}"/></a:gs>'
        for p, c in stops
    )
    grad = etree.fromstring(
        f'<a:gradFill xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
        f'<a:gsLst>{pos}</a:gsLst>'
        f'<a:lin ang="{int(angle_deg*60000)}" scaled="1"/>'
        f'</a:gradFill>'
    )
    spPr.insert(idx, grad)


def slide(bg=PAPER):
    """Обычный слайд: фон + верхняя красная линейка + футер с номером."""
    s = prs.slides.add_slide(BLANK)
    rect(s, 0, 0, SW, SH, bg)
    rect(s, 0, 0, SW, Inches(0.09), RED)
    PAGE[0] += 1
    txt(s, Inches(0.55), Inches(7.08), Inches(8), Inches(0.3),
        [{"t": "СТУДЕНЧЕСКИЙ ПЛАНЕР", "size": 9, "color": FAINT, "bold": True}])
    txt(s, Inches(12.35), Inches(7.08), Inches(0.5), Inches(0.3),
        [{"t": f"{PAGE[0]:02d}", "size": 9, "color": FAINT, "align": PP_ALIGN.RIGHT}])
    return s


def ghost_num(s, n, color=GREY_M):
    """Крупный полупрозрачный номер слайда в правом нижнем углу."""
    txt(s, Inches(11.7), Inches(5.7), Inches(1.5), Inches(1.6),
        [{"t": f"{n:02d}", "font": SERIF, "size": 72, "color": color}])


def head(s, kicker, title, sub=None, top=0.55):
    """Шапка слайда: красный квадрат + капитель + серифный заголовок."""
    rect(s, Inches(top), Inches(0.62), Inches(0.14), Inches(0.14), RED)
    txt(s, Inches(top + 0.24), Inches(0.55), Inches(12), Inches(0.3),
        [{"t": kicker.upper(), "size": 11, "bold": True, "color": RED}])
    txt(s, Inches(top), Inches(0.9), Inches(12.2), Inches(1.0),
        [{"t": title, "font": SERIF, "size": 32, "color": INK}])
    y = Inches(1.95)
    if sub:
        txt(s, Inches(top), y, Inches(12.2), Inches(0.4),
            [{"t": sub, "size": 14, "color": MUTED}])
        y = Inches(2.35)
    rect(s, Inches(top), y, Inches(1.2), Pt(3), RED)
    return y + Inches(0.35)


def card(s, x, y, w, h, fill=WHITE, line=GREY_M, radius=0.03):
    return rect(s, x, y, w, h, fill, line=line, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=radius)


def badge(s, x, y, w, text, fg, bg, size=10.5):
    sh = rect(s, x, y, w, Inches(0.3), bg, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5)
    tf = sh.text_frame
    tf.word_wrap = False
    tf.margin_left = tf.margin_right = Inches(0.08)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = text
    _set_font(r, SANS, size, True, fg)
    return sh


def bullet(s, x, y, w, items, color=INK, gap=10, size=13, mark_color=RED):
    """Список с красными квадратными маркерами."""
    for t in items:
        rect(s, x, y + Inches(0.09), Inches(0.09), Inches(0.09), mark_color)
        txt(s, x + Inches(0.25), y, w - Inches(0.25), Inches(0.4),
            [{"t": t, "size": size, "color": color, "line_spacing": 1.15}])
        y += Inches(0.42)
    return y


# ═══════════ 1. ТИТУЛ ═══════════
s = prs.slides.add_slide(BLANK)
bg = rect(s, 0, 0, SW, SH, WHITE)
grad_fill(bg, [(0.0, "FFFFFF"), (0.6, "FAFAF8"), (1.0, "FBE9EA")], angle_deg=120)
rect(s, Inches(0.0), Inches(0), SW, Inches(0.16), RED)
rect(s, Inches(9.6), Inches(-1.5), Inches(5.5), Inches(5.5), GREY_P, shape=MSO_SHAPE.OVAL)
rect(s, Inches(11.4), Inches(4.6), Inches(4.2), Inches(4.2), RED_SOFT, shape=MSO_SHAPE.OVAL)
# логотип-метка
rect(s, Inches(0.55), Inches(0.62), Inches(0.95), Inches(0.4), RED, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.25)
txt(s, Inches(0.55), Inches(0.62), Inches(0.95), Inches(0.4),
    [{"t": "ПЛ", "font": SERIF, "size": 22, "bold": True, "color": WHITE, "align": PP_ALIGN.CENTER}],
    anchor=MSO_ANCHOR.MIDDLE)
rect(s, Inches(1.7), Inches(0.72), Pt(1.5), Inches(0.3), GREY_M)
txt(s, Inches(1.95), Inches(0.6), Inches(8), Inches(0.4),
    [{"t": "ЗАЩИТА ПРОЕКТА · МДК.01.13 · УПРАВЛЕНИЕ ПРОГРАММНЫМИ ПРОЕКТАМИ",
      "size": 11, "bold": True, "color": GREY_D}])
txt(s, Inches(0.55), Inches(1.9), Inches(11.8), Inches(3.4), [
    {"t": "Студенческий", "font": SERIF, "size": 68, "color": INK, "space_after": 0},
    {"t": "планер", "font": SERIF, "size": 68, "color": RED, "space_after": 0},
])
rect(s, Inches(0.6), Inches(5.15), Inches(1.6), Pt(5), RED)
txt(s, Inches(0.55), Inches(5.45), Inches(11.5), Inches(1.3), [
    {"t": "Веб-сервис для учёбы: задачи и дедлайны в одном месте, "
          "приоритет подсказывает локальная языковая модель.",
     "size": 17, "color": MUTED, "line_spacing": 1.3, "space_after": 10},
    {"runs": [
        ("Кошкин Артём", {"bold": True, "color": INK}),
        (" — Backend, тесты      ", {"color": MUTED}),
        ("·      ", {"color": GREY_M}),
        ("Гайнутдинов Рузаль", {"bold": True, "color": INK}),
        (" — Frontend, аналитика", {"color": MUTED}),
    ], "size": 13.5},
])
PAGE[0] += 1

# ═══════════ 2. ПРОБЛЕМА И ЦЕЛЬ ═══════════
s = slide()
y = head(s, "Проблема", "Дедлайны тонут в чатах и заметках",
         "Почему вообще нужен этот сервис")
ghost_num(s, 2)
# большая цитата
q = card(s, Inches(0.55), y, Inches(12.25), Inches(1.7), fill=RED_PALE, line=RED_SOFT)
rect(s, Inches(0.55), y + Inches(0.3), Inches(0.07), Inches(1.1), RED)
txt(s, Inches(1.0), y + Inches(0.35), Inches(11.4), Inches(1.0), [
    {"t": "«Записываю ДЗ в заметки и чат группы — часть дедлайнов узнаю "
          "от одногруппников. К концу недели половина работы не сделана.»",
     "font": SERIF, "size": 19, "italic": True, "color": INK, "line_spacing": 1.2},
])
c1 = card(s, Inches(0.55), Inches(4.6), Inches(5.95), Inches(2.1))
txt(s, Inches(0.95), Inches(4.85), Inches(5.2), Inches(1.7), [
    {"t": "ПОРТРЕТ", "size": 10, "bold": True, "color": RED, "space_after": 10},
    {"t": "Александр, 20 лет, 4 курс IT", "font": SERIF, "size": 17, "color": INK, "space_after": 6},
    {"t": "Боль: дедлайны разбросаны по заметкам телефона и чатам, их легко "
          "пропустить, а универсальные таск-менеджеры перегружены для учёбы.",
     "size": 13, "color": MUTED, "line_spacing": 1.25},
])
c2 = card(s, Inches(6.8), Inches(4.6), Inches(5.95), Inches(2.1))
txt(s, Inches(7.2), Inches(4.85), Inches(5.2), Inches(1.7), [
    {"t": "ЦЕЛЬ", "size": 10, "bold": True, "color": RED, "space_after": 10},
    {"t": "Один экран вместо десяти чатов", "font": SERIF, "size": 17, "color": INK, "space_after": 6},
    {"t": "Задача с предметом и датой → приоритет (подскажет ИИ) → обзор "
          "недели → отметка выполнения. Осваивается за 5 минут.",
     "size": 13, "color": MUTED, "line_spacing": 1.25},
])

# ═══════════ 3. АРХИТЕКТУРА — схема ═══════════
s = slide()
y = head(s, "Архитектура", "Как это работает",
         "От формы задачи до сохранённого результата")
ghost_num(s, 3)
nodes = [
    ("ВХОД", "Название, предмет, дедлайн, приоритет — и кнопка «ИИ-приоритет»"),
    ("API", "FastAPI: проверка сессии, валидация дат и приоритета"),
    ("ХРАНИЛИЩЕ", "SQLite: users · sessions · tasks. Пароли — PBKDF2-хэши"),
    ("РЕЗУЛЬТАТ", "Список, «эта неделя», отметки — всё переживает перезапуск"),
]
x = Inches(0.55); w = Inches(2.85); gap = Inches(0.3); h = Inches(2.3)
for i, (t, d) in enumerate(nodes):
    nx = x + i * (w + gap)
    card(s, nx, y + Inches(0.2), w, h)
    rect(s, nx + Inches(0.25), y + Inches(0.5), Inches(0.5), Inches(0.34), RED,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.25)
    txt(s, nx + Inches(0.25), y + Inches(0.5), Inches(0.5), Inches(0.34),
        [{"t": f"{i+1}", "size": 13, "bold": True, "color": WHITE, "align": PP_ALIGN.CENTER}],
        anchor=MSO_ANCHOR.MIDDLE)
    txt(s, nx + Inches(0.25), y + Inches(1.05), w - Inches(0.5), Inches(0.5),
        [{"t": t, "font": SERIF, "size": 18, "color": INK}])
    txt(s, nx + Inches(0.25), y + Inches(1.6), w - Inches(0.5), Inches(0.9),
        [{"t": d, "size": 11.5, "color": MUTED, "line_spacing": 1.2}])
    if i < 3:
        ar = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, nx + w + Inches(0.02),
                                 y + Inches(1.15), gap, Inches(0.34))
        ar.fill.solid(); ar.fill.fore_color.rgb = RED; ar.line.fill.background()
        ar.shadow.inherit = False
# тёмная плашка про ИИ
yy = y + Inches(2.9)
rect(s, Inches(0.55), yy, Inches(12.25), Inches(1.5), DARK, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.04)
txt(s, Inches(0.95), yy + Inches(0.28), Inches(11.5), Inches(1.0), [
    {"runs": [
        ("Ollama · gemma3:4b   ", {"font": SERIF, "size": 16, "bold": True, "color": RGBColor(0xFF,0x8A,0x8F)}),
        ("— кнопка «ИИ-приоритет» просит модель оценить задачу. Если модель "
         "недоступна, включается эвристика: дедлайн и слова «экзамен», «зачёт». "
         "Сервис не ломается — это проверено тестом ТС-10.",
         {"size": 13.5, "color": RGBColor(0xD6,0xD6,0xD0)}),
    ], "line_spacing": 1.3},
])

# ═══════════ 4–5. ИНТЕРФЕЙС ═══════════
def ui_slide(title, sub, items):
    s = slide()
    y = head(s, "Интерфейс", title, sub)
    ghost_num(s, 4 if "Путь" in title else 5)
    x = Inches(0.55); w = Inches(5.95)
    for fn, cap in items:
        path = SHOTS / fn
        if path.exists():
            pic = s.shapes.add_picture(str(path), x, y + Inches(0.1), width=w)
            fr = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                    x - Inches(0.05), y + Inches(0.05),
                                    w + Inches(0.1), pic.height + Inches(0.1))
            fr.fill.solid(); fr.fill.fore_color.rgb = WHITE
            fr.line.color.rgb = GREY_M; fr.line.width = Pt(1)
            fr.shadow.inherit = False
            fr.adjustments[0] = 0.02
            fr._element.addnext(pic._element)
        txt(s, x, y + Inches(0.1) + Inches(3.42), w, Inches(0.4),
            [{"t": cap, "size": 12.5, "color": MUTED, "align": PP_ALIGN.CENTER}])
        x += Inches(6.25)
    return s

ui_slide("Путь пользователя", "Вход → задача → неделя → выполнение",
         [("01_avtorizaciya.png", "Вход и регистрация"),
          ("02_glavnaya.png", "Форма задачи и «эта неделя»")])
ui_slide("Список и отметки", "Предмет, приоритет, дедлайн — всё в одной строке",
         [("03_zadachi.png", "Редактирование и удаление по наведению"),
          ("04_vypolneno.png", "Выполненное зачёркивается, счётчик живёт")])

# ═══════════ 6. КОД ═══════════
s = slide()
y = head(s, "Код", "Три места, где живёт логика",
         "Показываем не весь проект — только ключевые решения")
ghost_num(s, 6)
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
        '@app.get("/api/week") — обзор недели',
        "PUT/DELETE /api/tasks/{id} — правка",
        "401 без cookie-сессии на всех /api/*",
    ]),
]
x = Inches(0.55); w = Inches(3.9); gap = Inches(0.28)
for fn, tag, lines in blocks:
    top = y + Inches(0.15)
    rect(s, x, top, w, Inches(3.6), DARK, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.04)
    txt(s, x + Inches(0.28), top + Inches(0.22), w - Inches(0.56), Inches(0.3),
        [{"t": fn, "font": MONO, "size": 12, "bold": True, "color": RGBColor(0xFF,0x8A,0x8F)}])
    badge(s, x + w - Inches(1.15), top + Inches(0.2), Inches(0.95), tag, WHITE, RED)
    tb = s.shapes.add_textbox(x + Inches(0.28), top + Inches(0.72), w - Inches(0.56), Inches(2.7))
    tf = tb.text_frame; tf.word_wrap = True
    for j, l in enumerate(lines):
        p = tf.paragraphs[0] if j == 0 else tf.add_paragraph()
        p.space_after = Pt(8)
        r = p.add_run(); r.text = "  " + l
        _set_font(r, MONO, 11.5, False, RGBColor(0xD8,0xD8,0xD2))
    x += w + gap
txt(s, Inches(0.55), y + Inches(3.95), Inches(12.2), Inches(0.6), [
    {"t": "Как это связано с интерфейсом:  ", "size": 13, "bold": True, "color": INK},
    {"t": "клик по галочке → POST /api/tasks/{id}/done → storage.update → задача "
          "перерисовывается зачёркнутой. Кнопка «ИИ-приоритет» → POST "
          "/api/suggest-priority → llm.suggest_priority → select приоритета.",
     "size": 13, "color": MUTED},
])

# ═══════════ 7. УСТАВ / ПАСПОРТ / ИТОГ ═══════════
s = slide()
y = head(s, "План и факт", "Устав, паспорт и итог",
         "Планировали — реализовали — чем подтверждаем")
ghost_num(s, 7)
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
tbl_shape = s.shapes.add_table(len(rows), 4, Inches(0.55), y + Inches(0.05), Inches(12.25), Inches(4.95))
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
        _set_font(r, SANS, 11.5 if ri else 12.5, ri == 0 or ci == 2, WHITE if ri == 0 else INK)
        cell.fill.solid()
        if ri == 0:
            cell.fill.fore_color.rgb = DARK
        else:
            cell.fill.fore_color.rgb = WHITE if ri % 2 else PAPER
            if ci == 0:
                cell.fill.fore_color.rgb = RED_PALE

# ═══════════ 8. ТЕСТОВЫЙ СЦЕНАРИЙ ═══════════
s = slide()
y = head(s, "Проверка качества", "Тестовый сценарий",
         "Как проверяли: вход → действие → факт → статус")
ghost_num(s, 8)
c = card(s, Inches(0.55), y + Inches(0.1), Inches(12.25), Inches(4.7), fill=WHITE)
rect(s, Inches(0.55), y + Inches(0.1), Inches(0.07), Inches(4.7), RED)
txt(s, Inches(1.0), y + Inches(0.42), Inches(11.4), Inches(0.4), [
    {"t": "ФТ-04 · Просмотр задач на текущую неделю", "font": SERIF, "size": 18, "color": INK},
])
txt(s, Inches(1.0), y + Inches(0.95), Inches(11.4), Inches(1.6), [
    {"t": "Исходные данные:  ", "size": 13.5, "bold": True, "color": INK},
    {"t": "«Сдать ДЗ по математике» — дедлайн 18.12 (внутри недели 14–20.12); "
          "«Эссе по истории» — 25.12 (вне недели).", "size": 13.5, "color": MUTED, "space_after": 10},
    {"t": "Действие:  ", "size": 13.5, "bold": True, "color": INK},
    {"t": "GET /api/week под сессией пользователя.", "size": 13.5, "color": MUTED, "space_after": 10},
    {"t": "Ожидание:  ", "size": 13.5, "bold": True, "color": INK},
    {"t": "в обзоре только задача на 18.12.", "size": 13.5, "color": MUTED, "space_after": 10},
])
fx = rect(s, Inches(1.0), y + Inches(2.6), Inches(11.35), Inches(1.35), DARK,
          shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
txt(s, Inches(1.3), y + Inches(2.8), Inches(10.8), Inches(0.95), [
    {"runs": [
        ("Факт:  ", {"font": MONO, "size": 12, "bold": True, "color": RGBColor(0xFF,0x8A,0x8F)}),
        ('{"week_start":"2026-12-14","week_end":"2026-12-20","tasks":[{"id":8,...}]}',
         {"font": MONO, "size": 11.5, "color": RGBColor(0xD8,0xD8,0xD2)}),
    ], "space_after": 4},
    {"t": "совпало с ожиданием", "size": 11, "color": RGBColor(0x9A,0x9A,0x94)},
])
badge(s, Inches(11.1), y + Inches(4.1), Inches(1.3), "ПРОЙДЕНО", WHITE, OK)
txt(s, Inches(1.0), y + Inches(4.15), Inches(9.8), Inches(0.4), [
    {"t": "Всего прогнано 13 сценариев: регистрация, вход, CRUD, неделя, ИИ, отказ без авторизации. "
          "Полный отчёт — docs/testovye_scenarii_i_rezultaty.md.", "size": 12, "color": MUTED},
])

# ═══════════ 9. ГОТОВНОСТЬ ═══════════
s = slide()
y = head(s, "Итог", "Готовность проекта",
         "Что подтверждено — и что честно осталось")
ghost_num(s, 9)
c1 = card(s, Inches(0.55), y + Inches(0.1), Inches(5.95), Inches(4.6))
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
txt(s, Inches(0.95), y + Inches(0.85), Inches(5.2), Inches(3.7), [
    {"runs": [("✓  ", {"color": OK, "bold": True}), (t, {"size": 13, "color": INK})],
     "space_after": 13} for t in done_items
])
c2 = card(s, Inches(6.8), y + Inches(0.1), Inches(5.95), Inches(4.6), fill=PAPER)
txt(s, Inches(7.2), y + Inches(0.4), Inches(5.2), Inches(0.4), [
    {"t": "ОГРАНИЧЕНИЯ", "size": 11, "bold": True, "color": RED, "space_after": 14},
])
lim_items = [
    "Нет восстановления пароля и подтверждения email",
    "Недельный обзор — только текущая неделя",
    "Нет напоминаний и групповых задач (вне MVP)",
    "Десктопная сборка .app — лаунчер, пересборка не нужна",
    "Хостинг и 10 тестовых пользователей — следующий этап",
]
txt(s, Inches(7.2), y + Inches(0.85), Inches(5.2), Inches(3.7), [
    {"runs": [("—  ", {"color": RED, "bold": True}), (t, {"size": 13, "color": MUTED})],
     "space_after": 13} for t in lim_items
])

# ═══════════ 10. ФИНАЛ ═══════════
s = prs.slides.add_slide(BLANK)
bg10 = rect(s, 0, 0, SW, SH, WHITE)
grad_fill(bg10, [(0.0, "FFFFFF"), (0.55, "FAFAF8"), (1.0, "FBE9EA")], angle_deg=240)
rect(s, Inches(0.0), Inches(SH - Inches(0.16)), SW, Inches(0.16), RED)
rect(s, Inches(-1.5), Inches(-1.5), Inches(6), Inches(6), GREY_P, shape=MSO_SHAPE.OVAL)
rect(s, Inches(9.0), Inches(4.4), Inches(5), Inches(5), RED_SOFT, shape=MSO_SHAPE.OVAL)
txt(s, Inches(0.55), Inches(2.55), Inches(12), Inches(1.6), [
    {"t": "Спасибо за внимание", "font": SERIF, "size": 58, "color": INK},
])
rect(s, Inches(0.6), Inches(4.15), Inches(1.4), Pt(5), RED)
txt(s, Inches(0.55), Inches(4.45), Inches(12), Inches(0.6), [
    {"t": "Вопросы?", "font": SERIF, "size": 30, "color": RED},
])
txt(s, Inches(0.55), Inches(5.7), Inches(12), Inches(0.4), [
    {"t": "Студенческий планер · FastAPI + SQLite + Ollama · docs/Student_Planner_zashchita.pptx",
     "size": 12, "color": FAINT},
])
PAGE[0] += 1

prs.save(OUT)
print(f"saved: {OUT} ({PAGE[0]} slides)")
