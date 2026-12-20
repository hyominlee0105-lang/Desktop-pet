# -*- coding: utf-8 -*-
"""
바탕화면 고양이 + 포스트잇  (Windows / Python 3.8+ / 추가 설치 없음)

- 고양이는 작업표시줄 위에서 대부분 잠을 자요. 가끔 생선을 물고 와서 먹어요.
- 고양이를 클릭하면 애교 / 짜증 / 할퀴기 중 하나로 반응해요.
- 켤 때마다 고양이 털 무늬가 바뀌어요 (치즈, 삼색, 고등어, 샴, 러시안블루, 턱시도, 까망이).
- 포스트잇은 쓸 때는 평평하게, 붙이면 살짝 기울어져요. 빨간 핀을 뽑으면 종이가 떨어져요.
- 응원 문구 / 할 일은 문서\\MotivationPet 폴더의 txt 파일을 고치면 바뀌어요.
"""
import tkinter as tk
import tkinter.font as tkfont
from tkinter import messagebox
import ctypes
import json
import math
import os
import random
import time

# ======================= 설정 (마음대로 바꿔보세요) =======================
SCALE = 1.2              # 고양이 크기 (작게 1.0 ~ 크게 1.6)
FISH_MINUTES = (8, 14)   # 생선을 가져오는 간격(분) 최소~최대
FRAME_MS = 50            # 애니메이션 속도
FONT = "맑은 고딕"
TRANS = "#010101"        # 투명 처리용 색 (건드리지 마세요)

APP_DIR = os.environ.get("PET_DIR") or os.path.join(os.path.expanduser("~"), "Documents", "MotivationPet")
os.makedirs(APP_DIR, exist_ok=True)
NOTES_FILE = os.path.join(APP_DIR, "notes.json")
QUOTES_FILE = os.path.join(APP_DIR, "quotes.txt")
TODO_FILE = os.path.join(APP_DIR, "todo.txt")
SETTINGS_FILE = os.path.join(APP_DIR, "settings.json")

DEFAULT_QUOTES = [
    "오늘도 한 걸음씩, 충분히 잘하고 있다옹 ♥",
    "완벽하지 않아도 괜찮다옹. 시작한 것만으로 절반은 한 거다옹!",
    "작은 일 하나만 끝내도 오늘은 성공이다옹 ★",
    "어제의 나보다 조금만 나아지면 충분하다옹.",
    "지금 하는 노력은 반드시 쌓이고 있다옹.",
    "물 한 잔 마시고, 어깨 한 번 쭉 펴보라옹 ☀",
    "힘들 땐 잠깐 쉬어도 된다옹. 나처럼 말이다옹.",
    "당신이 하는 일은 누군가에게 정말 큰 힘이 된다옹.",
    "할 수 있다옹. 지금까지도 잘 해왔잖냐옹!",
    "오늘 하루도 수고 많았다옹. 정말로.",
]
ANNOYED_LINES = ["냥!? 왜 건드리냐옹!", "하악! 방해하지 마라옹!", "지금 바쁘다옹… 저리 가라옹!", "흥. 만지지 말라옹."]
WAKE_LINES = ["…zZ 누가 깨웠냐옹!", "으냥… 지금 꿈에서 참치 먹고 있었다옹!", "하품… 아직 졸리다옹. 더 잘 거다옹."]
SCRATCH_LINES = ["냥냥펀치!", "할퀴겠다옹! 샤샥!", "이건 경고다옹! 슥슥!"]
BUSY_LINES = ["생선 가져오는 중이다옹! 잠깐만!", "식사 중이다옹… 방해 금지!", "조금만 기다리라옹~"]
FISH_LINES = ["생선 잡아왔다옹!", "오늘의 간식이다옹. 맛있겠다옹~"]

PASTELS = [  # (종이색, 테두리색)  처음엔 노랑, 추가할수록 다음 색
    ("#FFF2A6", "#E2CC62"),  # 노랑
    ("#FFD3E0", "#E5A3BA"),  # 연분홍
    ("#D8F5C6", "#A2CF86"),  # 연두
    ("#D2E9FF", "#8FBBE6"),  # 하늘
    ("#E6DAFF", "#B8A5E8"),  # 연보라
    ("#FFE3C7", "#E8BC8C"),  # 살구
    ("#CFF5EE", "#8DD1C4"),  # 민트
]

# ======================= 유틸 =======================
SCREEN = [1920, 1080]


def enable_dpi_awareness():
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def work_area():
    """작업표시줄을 뺀 화면 영역 (left, top, right, bottom)"""
    try:
        from ctypes import wintypes
        r = wintypes.RECT()
        ctypes.windll.user32.SystemParametersInfoW(48, 0, ctypes.byref(r), 0)
        return r.left, r.top, r.right, r.bottom
    except Exception:
        return 0, 0, SCREEN[0], SCREEN[1] - 40


def set_transparent(w):
    try:
        w.attributes("-transparentcolor", TRANS)
    except tk.TclError:
        pass


def read_lines(path):
    try:
        with open(path, "r", encoding="utf-8-sig") as f:
            return [ln.strip() for ln in f if ln.strip()]
    except Exception:
        return []


def load_json(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def save_json(path, obj):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(obj, f, ensure_ascii=False, indent=1)
    except Exception:
        pass


def log_error(exc_info=None):
    """.pyw는 오류가 화면에 안 보여서 error.log 파일에 기록해요"""
    try:
        import traceback
        with open(os.path.join(APP_DIR, "error.log"), "a", encoding="utf-8") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M:%S") + "\n")
            if exc_info:
                f.write("".join(traceback.format_exception(*exc_info)) + "\n")
            else:
                f.write(traceback.format_exc() + "\n")
    except Exception:
        pass


def ensure_files():
    if not os.path.exists(QUOTES_FILE):
        with open(QUOTES_FILE, "w", encoding="utf-8") as f:
            f.write("\n".join(DEFAULT_QUOTES))
    if not os.path.exists(TODO_FILE):
        with open(TODO_FILE, "w", encoding="utf-8") as f:
            f.write("수급자 업무수행일지 작성\n한문 단어 복습")


def _rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def mix(c1, c2, t):
    a, b = _rgb(c1), _rgb(c2)
    return "#%02x%02x%02x" % tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def lit(c, f):
    """f>0 밝게, f<0 어둡게"""
    return mix(c, "#ffffff", f) if f >= 0 else mix(c, "#000000", -f)


# ======================= 로우폴리 고양이 그림 =======================
EAR_IN = "#F7A8B8"
NOSE = "#EE8A9E"
DARK = "#26262C"
WHISK = "#7A7A84"

BREEDS = [
    dict(name="치즈냥", kind="tabby", body="#F2A34E", belly="#FFDDAA", mark="#C8742A", eye="#8AC24A"),
    dict(name="삼색냥", kind="calico", body="#F8F3EA", belly="#FFFFFF", o="#EE9A45", k="#3E3A3F", eye="#D9A23A"),
    dict(name="고등어냥", kind="tabby", body="#939FAC", belly="#D9DEE3", mark="#4F5965", eye="#C8D84B"),
    dict(name="샴냥", kind="siamese", body="#F2E4CC", belly="#FAF1E0", point="#5E4A3C", eye="#4FA3E0"),
    dict(name="러시안블루", kind="plain", body="#7E93AA", belly="#A9BACB", eye="#5DBB63"),
    dict(name="턱시도냥", kind="tux", body="#3F4048", belly="#FFFFFF", eye="#E8C547"),
    dict(name="까망이", kind="plain", body="#35353D", belly="#4A4A55", eye="#F2C94C"),
]


def sh(pts, dx=0.0, dy=0.0):
    return [(x + dx, y + dy) for x, y in pts]


def mir(pts):
    return [(64 - x, y) for x, y in pts]


class Ops:
    """그림 명령 모음 (canvas에 그리기 전 단계)"""

    def __init__(self):
        self.items = []

    def poly(self, pts, fill):
        self.items.append(("p", list(pts), fill, 0))

    def line(self, pts, color, w=1.0):
        self.items.append(("l", list(pts), color, w))

    def text(self, x, y, s, color, size):
        self.items.append(("t", (x, y), s, color, size))

    def fan(self, c, ring, base, shades):
        n = len(ring)
        for i in range(n):
            self.poly([c, ring[i], ring[(i + 1) % n]], lit(base, shades[i]))

    def tube(self, pts, width, colors):
        for i in range(len(pts) - 1):
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]
            dx, dy = x1 - x0, y1 - y0
            L = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / L * width / 2, dx / L * width / 2
            ex, ey = dx / L * 0.7, dy / L * 0.7
            self.poly([(x0 - ex + nx, y0 - ey + ny), (x1 + ex + nx, y1 + ey + ny),
                       (x1 + ex - nx, y1 + ey - ny), (x0 - ex - nx, y0 - ey - ny)], colors[i % len(colors)])
        cx, cy = pts[-1]
        r = width / 2
        self.poly([(cx + r * math.cos(a), cy + r * math.sin(a)) for a in
                   [i * math.pi / 3 + 0.5 for i in range(6)]], colors[(len(pts) - 2) % len(colors)])


def _eye_left(face, col):
    """왼쪽 눈 (오른쪽 눈은 좌우반전). 반환: [(종류, 점들, 색, 굵기)]"""
    cx, cy = 26.5, 22.0
    if face == "happy":
        return [("l", [(cx - 3, cy + 1.2), (cx, cy - 2.2), (cx + 3, cy + 1.2)], DARK, 1.8)]
    if face == "blink":
        return [("l", [(cx - 3, cy), (cx + 3, cy)], DARK, 1.8)]
    if face == "angry":
        return [("p", [(cx - 3.2, cy - 2), (cx + 3.2, cy + 0.6), (cx + 3.2, cy + 3), (cx - 3.2, cy + 3)], col, 0),
                ("p", [(cx + 0.2, cy + 0.6), (cx + 1.4, cy + 1.8), (cx + 0.2, cy + 3), (cx - 1, cy + 1.8)], DARK, 0),
                ("l", [(cx - 5, cy - 4.2), (cx + 4, cy - 0.6)], DARK, 1.8)]
    return [("p", [(cx - 3.2, cy), (cx, cy - 3.3), (cx + 3.2, cy), (cx, cy + 3.2)], col, 0),
            ("p", [(cx, cy - 2.3), (cx + 1.3, cy), (cx, cy + 2.3), (cx - 1.3, cy)], DARK, 0),
            ("p", [(cx - 1.8, cy - 2), (cx - 0.5, cy - 2), (cx - 0.5, cy - 0.7), (cx - 1.8, cy - 0.7)], "#FFFFFF", 0)]


def _put_eyes(o, face, col, dx, dy):
    for kind, pts, c, w in _eye_left(face, col):
        pl = sh(pts, dx, dy)
        pr = mir(pl if dx == 0 and dy == 0 else sh(pts, -dx, dy))
        if kind == "p":
            o.poly(pl, c)
            o.poly(pr, c)
        else:
            o.line(pl, c, w)
            o.line(pr, c, w)


def art_sit(b, face="open", ears="up", swing=0.0, paw=None, pawf=0, blush=False,
            mouth="none", hdx=0.0, hdy=0.0, fx=()):
    o = Ops()
    base, belly, kind = b["body"], b["belly"], b["kind"]
    pawc = b["point"] if kind == "siamese" else belly
    legc = b["point"] if kind == "siamese" else lit(base, -0.06)

    # --- 꼬리
    tail = [(45, 49), (54, 48), (59, 40), (57 + 3 * swing, 31)]
    if kind == "tabby":
        tc = [lit(base, -.04), b["mark"], lit(base, -.12)]
    elif kind == "calico":
        tc = [b["o"], lit(b["o"], -.12), b["k"]]
    elif kind == "siamese":
        tc = [lit(b["point"], .06), b["point"], lit(b["point"], -.1)]
    else:
        tc = [lit(base, -.04), lit(base, -.14), lit(base, -.22)]
    o.tube(tail, 5, tc)

    # --- 몸통
    o.fan((32, 42), [(23, 30), (41, 30), (47, 42), (45, 50), (19, 50), (17, 42)], base,
          [.12, -.04, -.14, -.18, -.04, .08])
    o.poly([(28, 31), (36, 31), (32, 45)], lit(belly, -.02))
    if kind == "tabby":
        for p in ([(18, 37), (24, 36), (24, 39), (17.5, 40.5)], [(17.5, 43), (23.5, 42), (23.5, 45), (18, 46.5)]):
            o.poly(p, b["mark"])
            o.poly(mir(p), lit(b["mark"], -.1))
    elif kind == "calico":
        o.poly([(17, 42), (23, 30), (27, 31), (25, 42), (26, 50), (19, 50)], lit(b["o"], -.02))
        o.poly([(41, 30), (47, 42), (45, 50), (37, 50), (39, 40)], lit(b["k"], .02))
    # 앞다리
    lg = [(26, 42), (31, 42), (31, 50), (25, 50)]
    o.poly(lg, legc)
    o.poly(mir(lg), lit(legc, -.08))
    pw = [(25, 47), (31, 47), (31, 50), (24.5, 50)]
    o.poly(pw, pawc)
    o.poly(mir(pw), lit(pawc, -.06))

    # --- 귀
    if ears == "flat":
        le, li = [(14, 20), (6, 15), (22, 11)], [(15, 18), (11, 16), (20, 13)]
    else:
        le, li = [(17, 18), (19, 2), (30, 11)], [(20, 14), (21, 6), (27, 11)]
    if kind == "calico":
        cl, cr = b["o"], b["k"]
    elif kind == "siamese":
        cl = cr = b["point"]
    else:
        cl = cr = base
    o.poly(sh(le, hdx, hdy), lit(cl, .06))
    o.poly(sh(mir(le), hdx, hdy), lit(cr, -.08))
    o.poly(sh(li, hdx, hdy), EAR_IN)
    o.poly(sh(mir(li), hdx, hdy), lit(EAR_IN, -.1))

    # --- 머리
    ring = sh([(22, 12), (42, 12), (48, 21), (40, 31), (24, 31), (16, 21)], hdx, hdy)
    o.fan((32 + hdx, 21 + hdy), ring, base, [.16, .02, -.10, -.16, -.06, .10])
    if kind == "tabby":
        for p, c in (([(30, 12.5), (32, 18.5), (34, 12.5)], b["mark"]),
                     ([(25, 12.5), (27, 16.5), (28.8, 12.5)], b["mark"]),
                     ([(35.2, 12.5), (37, 16.5), (39, 12.5)], b["mark"])):
            o.poly(sh(p, hdx, hdy), c)
        for p in ([(16.6, 20), (21.5, 21.2), (21.5, 22.5), (17, 22)], [(17.5, 24), (22, 24.5), (22, 26), (18.5, 26.4)]):
            o.poly(sh(p, hdx, hdy), b["mark"])
            o.poly(sh(mir(p), hdx, hdy), b["mark"])
    elif kind == "calico":
        o.poly(sh([(22, 12), (31, 12), (29, 18), (23, 22), (16.5, 21)], hdx, hdy), lit(b["o"], .08))
        o.poly(sh([(42, 12), (35, 12), (37, 17), (44, 20.5), (47.5, 21)], hdx, hdy), lit(b["k"], .06))
    elif kind == "siamese":
        o.poly(sh([(25, 19), (39, 19), (41, 26), (32, 30.6), (23, 26)], hdx, hdy), lit(b["point"], .1))
    elif kind == "tux":
        o.poly(sh([(28, 24), (36, 24), (37.5, 29.5), (32, 31), (26.5, 29.5)], hdx, hdy), "#FFFFFF")

    _put_eyes(o, face, b["eye"], hdx, hdy)
    if blush:
        bl = [(20, 25.5), (25, 25.5), (22.5, 29)]
        o.poly(sh(bl, hdx, hdy), "#FF9DB0")
        o.poly(sh(mir(bl), hdx, hdy), "#FF9DB0")
    o.poly(sh([(30.4, 25.4), (33.6, 25.4), (32, 27.6)], hdx, hdy), NOSE)
    if mouth == "open":
        o.poly(sh([(29.2, 28.4), (34.8, 28.4), (32, 32.4)], hdx, hdy), "#7A1F2B")
        o.poly(sh([(29.5, 28.4), (30.9, 28.4), (30.2, 30.2)], hdx, hdy), "#FFFFFF")
        o.poly(sh([(33.1, 28.4), (34.5, 28.4), (33.8, 30.2)], hdx, hdy), "#FFFFFF")
    else:
        o.line(sh([(32, 27.6), (32, 29)], hdx, hdy), DARK, 1)
        o.line(sh([(29.6, 30.4), (32, 29), (34.4, 30.4)], hdx, hdy), DARK, 1)
    for ln in ([(19, 26.5), (8, 24.5)], [(19, 28.6), (9, 29.8)]):
        o.line(sh(ln, hdx, hdy), WHISK, 1)
        o.line(sh(mir(ln), hdx, hdy), WHISK, 1)

    # --- 앞발 동작
    if paw == "groom":
        pd = -2.0 if pawf else 1.0
        o.poly([(37, 42), (41.5, 42), (46, 31 + pd), (41.5, 29 + pd)], lit(base, -.05) if kind != "siamese" else b["point"])
        o.poly([(41.5, 29 + pd), (46, 31 + pd), (47.5, 28 + pd), (43, 26 + pd)], pawc)
    elif paw == "swipe":
        if pawf == 0:
            o.poly([(38, 41), (43, 41), (53, 25), (48, 22)], lit(base, -.05) if kind != "siamese" else b["point"])
            o.poly([(48, 22), (53, 25), (56, 22), (51, 18.5)], pawc)
            for ln in ([(54, 20), (57.5, 16)], [(55.5, 22), (59.5, 19)], [(56, 24.5), (60.5, 23)]):
                o.line(ln, "#F4F4F4", 1.2)
        else:
            o.poly([(38, 43), (43, 43), (55, 35), (51, 30)], lit(base, -.05) if kind != "siamese" else b["point"])
            o.poly([(51, 30), (55, 35), (58.5, 32), (54, 27)], pawc)
            for ln in ([(50, 9), (62, 25)], [(55, 8), (67, 24)], [(60, 7), (72, 23)]):
                o.line(ln, "#E53935", 2)
    for x, y, s, c, z in fx:
        o.text(x, y, s, c, z)
    return o


def _fish(o, x0, y, frac=1.0):
    """생선. frac<1 이면 머리쪽부터 먹혀서 뼈가 드러남"""
    blue, belly, fin = "#79B6D9", "#DCEEF8", "#5B93B5"
    L = 15.0
    o.poly([(x0 + L, y), (x0 + L + 6.5, y - 5), (x0 + L + 6.5, y + 5)], fin)
    if frac < 0.97:
        o.line([(x0 - 0.5, y), (x0 + L, y)], "#F4F4F4", 1.4)
        for rx in (2.5, 5.5, 8.5, 11.5):
            if x0 + rx < x0 + L * (1 - frac) + 1:
                o.line([(x0 + rx, y - 3), (x0 + rx, y + 3)], "#F4F4F4", 1)
        o.poly([(x0 - 1.5, y), (x0 + 1.5, y - 2.6), (x0 + 1.5, y + 2.6)], "#F4F4F4")
    if frac > 0.04:
        xs = x0 + L * (1 - frac)
        w = min(4.0, (L * frac) / 3)
        top, bot = y - 4, y + 4
        pts = [(xs, y), (xs + w, top), (x0 + L - 5, top), (x0 + L, y), (x0 + L - 5, bot), (xs + w, bot)]
        c = (xs + x0 + L) / 2
        o.fan((c, y), pts, blue, [.16, .04, -.06, -.18, -.04, .08])
        o.poly([pts[5], pts[4], (c, y + 0.5)], belly)
        if frac > 0.9:
            o.poly([(xs + 2.2, y - 1.8), (xs + 3.8, y - 1.8), (xs + 3.8, y - 0.4), (xs + 2.2, y - 0.4)], DARK)


def art_walk(b, frame=0, rest=False, fish=False, tailf=0.0):
    """옆모습 (오른쪽을 봄)"""
    o = Ops()
    base, belly, kind = b["body"], b["belly"], b["kind"]
    pawc = b["point"] if kind == "siamese" else belly
    legc = b["point"] if kind == "siamese" else base
    # 꼬리
    tx = 2.5 * tailf
    if kind == "tabby":
        tc = [lit(base, -.04), b["mark"], lit(base, -.12)]
    elif kind == "calico":
        tc = [b["o"], lit(b["o"], -.12), b["k"]]
    elif kind == "siamese":
        tc = [lit(b["point"], .06), b["point"], lit(b["point"], -.1)]
    else:
        tc = [lit(base, -.04), lit(base, -.14), lit(base, -.22)]
    o.tube([(9, 30), (4, 25), (3 + tx, 17), (6 + tx * 1.4, 10)], 4.6, tc)

    # 다리: 멀리 있는 다리 먼저
    if rest:
        offs = [0, 0, 0, 0]
    elif frame == 0:
        offs = [4, -5, -4, 5]      # far-hind, far-front, near-hind, near-front
    else:
        offs = [-4, 4, 5, -5]

    def leg(tx0, off, c, pc):
        fx = tx0 + off
        o.poly([(tx0 - 2.3, 36), (tx0 + 2.3, 36), (fx + 2.4, 49), (fx - 2.4, 49)], c)
        o.poly([(fx - 2.6, 47), (fx + 3.4, 47), (fx + 3.6, 50), (fx - 2.6, 50)], pc)

    leg(15, offs[0], lit(legc, -.2), lit(pawc, -.15))
    leg(38, offs[1], lit(legc, -.2), lit(pawc, -.15))

    # 몸통
    ring = [(8, 29), (15, 22), (31, 21), (43, 25), (46, 34), (38, 40), (17, 40), (8, 36)]
    o.fan((26, 30), ring, base, [.05, .15, .12, -.02, -.12, -.2, -.12, 0])
    o.poly([(17, 40), (38, 40), (27, 35.5)], lit(belly, -.03))
    if kind == "tabby":
        for p in ([(18, 22.5), (22, 21.5), (24, 29), (20, 30)], [(26, 21.2), (30, 21.2), (31, 29), (27, 29.4)],
                  [(34, 22), (38, 23.2), (37.5, 30), (33.5, 29.6)]):
            o.poly(p, b["mark"])
    elif kind == "calico":
        o.poly([(8, 29), (15, 22), (24, 22), (22, 32), (14, 36), (8, 36)], lit(b["o"], -.02))
        o.poly([(31, 21), (43, 25), (46, 34), (40, 38), (34, 30)], lit(b["k"], .02))

    leg(19, offs[2], legc, pawc)
    leg(42, offs[3], legc, pawc)

    # 목
    o.poly([(34, 22), (46, 20), (49, 29), (39, 36)], lit(base, -.05))
    # 머리
    o.poly([(46, 13), (46, 3.5), (52.5, 11)], lit(base if kind not in ("calico",) else b["k"], -.08) if kind != "siamese" else b["point"])
    ring = [(43, 20), (47, 12), (56, 12), (60, 19), (56, 27), (46, 27)]
    o.fan((51, 20), ring, base, [.05, .16, .08, -.04, -.14, -.06])
    ear_c = b["point"] if kind == "siamese" else (b["o"] if kind == "calico" else base)
    o.poly([(54, 11.5), (58.5, 3.5), (59.5, 14)], lit(ear_c, .06))
    o.poly([(55.5, 11.5), (58, 7), (58.6, 12.5)], EAR_IN)
    if kind == "tabby":
        for p in ([(50, 12.2), (51.2, 16), (52.4, 12.2)], [(53.5, 12.2), (54.6, 15.2), (55.6, 12.2)]):
            o.poly(p, b["mark"])
    elif kind == "calico":
        o.poly([(47, 12), (56, 12), (54, 18), (46, 22), (43, 20)], lit(b["o"], .06))
    elif kind == "siamese":
        o.poly([(52, 18), (60, 19), (56, 27), (48, 26)], lit(b["point"], .1))
    # 주둥이
    mz = lit(belly, -.02) if kind != "siamese" else lit(b["point"], .1)
    o.poly([(57, 18), (63, 22), (57, 26.5)], mz)
    o.poly([(62, 20.6), (64.6, 22), (62, 23.4)], NOSE)
    # 눈
    o.poly([(51.8, 19.2), (54, 17), (56.2, 19.2), (54, 21.4)], b["eye"])
    o.poly([(54, 17.9), (55.1, 19.2), (54, 20.6), (52.9, 19.2)], DARK)
    o.line([(60, 23.8), (66, 24.2)], WHISK, 1)
    o.line([(60, 22.8), (66, 21.2)], WHISK, 1)
    if fish:
        _fish(o, 59, 28 + (1.0 if frame else 0.0), 1.0)
    return o


def art_eat(b, bob=0, frac=1.0):
    """생선 먹는 모습 (옆모습, 고개를 숙임)"""
    o = Ops()
    base, belly, kind = b["body"], b["belly"], b["kind"]
    pawc = b["point"] if kind == "siamese" else belly
    legc = b["point"] if kind == "siamese" else base
    if kind == "tabby":
        tc = [lit(base, -.04), b["mark"], lit(base, -.12)]
    elif kind == "calico":
        tc = [b["o"], lit(b["o"], -.12), b["k"]]
    elif kind == "siamese":
        tc = [lit(b["point"], .06), b["point"], lit(b["point"], -.1)]
    else:
        tc = [lit(base, -.04), lit(base, -.14), lit(base, -.22)]
    o.tube([(7, 36), (3, 30), (4, 22), (8, 17)], 4.6, tc)
    for tx0, c in ((13, lit(legc, -.2)), (36, lit(legc, -.2))):
        o.poly([(tx0 - 2.3, 38), (tx0 + 2.3, 38), (tx0 + 2.4, 49), (tx0 - 2.4, 49)], c)
        o.poly([(tx0 - 2.6, 47), (tx0 + 3.4, 47), (tx0 + 3.6, 50), (tx0 - 2.6, 50)], lit(pawc, -.15))
    ring = [(6, 37), (12, 29), (28, 27), (40, 31), (44, 40), (34, 44), (14, 44)]
    o.fan((24, 36), ring, base, [.15, .14, .02, -.12, -.2, -.14, -.02])
    o.poly([(14, 44), (34, 44), (24, 40)], lit(belly, -.03))
    if kind == "tabby":
        for p in ([(16, 28.5), (20, 27.6), (22, 34), (18, 34.6)], [(24, 27.2), (28, 27.4), (29, 34), (25, 34)]):
            o.poly(p, b["mark"])
    elif kind == "calico":
        o.poly([(6, 37), (12, 29), (22, 28), (20, 38), (14, 44)], lit(b["o"], -.02))
        o.poly([(28, 27), (40, 31), (44, 40), (36, 43), (31, 34)], lit(b["k"], .02))
    for tx0 in (18, 41):
        o.poly([(tx0 - 2.3, 40), (tx0 + 2.3, 40), (tx0 + 2.4, 49), (tx0 - 2.4, 49)], legc)
        o.poly([(tx0 - 2.6, 47), (tx0 + 3.4, 47), (tx0 + 3.6, 50), (tx0 - 2.6, 50)], pawc)
    # 생선 (바닥)
    _fish(o, 60, 46.5, frac)
    # 목 + 머리 (아래로)
    dy = 1.2 * bob
    o.poly([(34, 29), (46, 33 + dy), (50, 44 + dy), (40, 42)], lit(base, -.05))
    ear_c = b["point"] if kind == "siamese" else (b["o"] if kind == "calico" else base)
    o.poly(sh([(47, 33), (47, 25.5), (53, 31)], 0, dy), lit(base if kind != "calico" else b["k"], -.08) if kind != "siamese" else b["point"])
    ring = sh([(44, 38), (48, 31.5), (57, 31.5), (62, 37.5), (58, 46), (48, 46)], 0, dy)
    o.fan((52.5, 38.5 + dy), ring, base, [.05, .16, .08, -.04, -.14, -.06])
    o.poly(sh([(55, 31), (59.5, 24.5), (60.5, 34)], 0, dy), lit(ear_c, .06))
    o.poly(sh([(56.4, 31), (59, 27.4), (59.6, 32.6)], 0, dy), EAR_IN)
    if kind == "tabby":
        for p in ([(51, 32.2), (52.2, 36), (53.4, 32.2)], [(54.5, 32.2), (55.6, 35.2), (56.6, 32.2)]):
            o.poly(sh(p, 0, dy), b["mark"])
    elif kind == "calico":
        o.poly(sh([(48, 31.5), (57, 31.5), (55, 37.5), (47, 41), (44, 38)], 0, dy), lit(b["o"], .06))
    elif kind == "siamese":
        o.poly(sh([(53, 37), (61, 38), (57, 46), (49, 45)], 0, dy), lit(b["point"], .1))
    o.poly(sh([(58, 38), (62.5, 42), (58, 46)], 0, dy), lit(belly, -.02) if kind != "siamese" else lit(b["point"], .1))
    o.poly(sh([(61.5, 40.6), (64, 42), (61.5, 43.4)], 0, dy), NOSE)
    o.line(sh([(52.6, 38.6), (55, 36.4), (57.4, 38.6)], 0, dy), DARK, 1.7)
    return o


def art_sleep(b, breath=0.0, tailx=0.0, zs=()):
    o = Ops()
    base, belly, kind = b["body"], b["belly"], b["kind"]
    pawc = b["point"] if kind == "siamese" else belly
    if kind == "tabby":
        tc = [lit(base, -.04), b["mark"], lit(base, -.12)]
    elif kind == "calico":
        tc = [b["o"], lit(b["o"], -.12), b["k"]]
    elif kind == "siamese":
        tc = [lit(b["point"], .06), b["point"], lit(b["point"], -.1)]
    else:
        tc = [lit(base, -.04), lit(base, -.14), lit(base, -.22)]
    o.tube([(11, 47), (5 + tailx, 43), (5 + tailx * 1.5, 36), (9 + tailx * 2, 31)], 4.6, tc)
    br = breath * 1.0
    ring = [(9, 47), (13, 36 - br * .4), (25, 30 - br), (40, 30 - br), (52, 38 - br * .4), (56, 48), (46, 51), (14, 51)]
    o.fan((30, 42), ring, base, [.02, .14, .18, .06, -.08, -.16, -.2, -.08])
    if kind == "tabby":
        for p in ([(20, 31 - br), (24, 30 - br), (26, 38), (22, 38.5)], [(29, 30 - br), (33, 30 - br), (34, 38), (30, 38.4)],
                  [(37, 30.6 - br), (41, 31.4 - br), (40, 38.5), (36, 38.2)]):
            o.poly(p, b["mark"])
    elif kind == "calico":
        o.poly([(9, 47), (13, 36), (25, 30 - br), (28, 40), (20, 48)], lit(b["o"], -.02))
        o.poly([(40, 30 - br), (52, 38), (56, 48), (46, 51), (42, 42)], lit(b["k"], .02))
    # 머리 (앞발 위에 올림)
    ear_c = b["point"] if kind == "siamese" else (b["o"] if kind == "calico" else base)
    o.poly([(41, 37), (42, 29.5), (47, 35)], lit(base if kind != "calico" else b["k"], -.06) if kind != "siamese" else b["point"])
    hring = [(39, 41), (43, 35), (52, 35), (56, 41), (52, 48), (42, 48)]
    o.fan((47.5, 41.5), hring, base, [.14, .16, .02, -.1, -.16, -.04])
    o.poly([(51, 35), (55.5, 29.5), (56.5, 38)], lit(ear_c, .04))
    if kind == "tabby":
        for p in ([(45.5, 35.2), (47, 39), (48.5, 35.2)], [(50, 35.2), (51.2, 38.2), (52.4, 35.2)]):
            o.poly(p, b["mark"])
    elif kind == "calico":
        o.poly([(43, 35), (52, 35), (50, 41), (42, 44), (39, 41)], lit(b["o"], .06))
    elif kind == "siamese":
        o.poly([(43, 40), (52, 40), (53, 46), (47.5, 48), (42, 46)], lit(b["point"], .1))
    elif kind == "tux":
        o.poly([(44, 43), (51, 43), (52, 47.5), (47.5, 48), (43, 47.5)], "#FFFFFF")
    o.line([(41.8, 41.6), (44.4, 43.8), (47, 41.6)], DARK, 1.5)
    o.line([(48.4, 41.6), (51, 43.8), (53.6, 41.6)], DARK, 1.5)
    o.poly([(46.4, 44.6), (49, 44.6), (47.7, 46.2)], NOSE)
    for pp in ([(40, 48), (47, 48), (47, 51), (39, 51)], [(48, 48), (55, 48), (56, 51), (48, 51)]):
        o.poly(pp, pawc)
    for x, y, s, c, z in zs:
        o.text(x, y, s, c, z)
    return o


# ======================= 그리기 (canvas) =======================
def paint(cv, ops, S, W_px, flip, ox, oy):
    cv.delete("all")

    def P(x, y):
        px = (x + ox) * S
        if flip:
            px = W_px - px
        return px, (y + oy) * S

    for it in ops.items:
        k = it[0]
        if k == "p":
            flat = [c for p in it[1] for c in P(*p)]
            cv.create_polygon(flat, fill=it[2], outline=it[2])
        elif k == "l":
            flat = [c for p in it[1] for c in P(*p)]
            cv.create_line(flat, fill=it[2], width=max(1, round(it[3] * S)), capstyle="round", joinstyle="round")
        else:
            x, y = P(*it[1])
            cv.create_text(x, y, text=it[2], fill=it[3], font=(FONT, -max(8, round(it[4] * S)), "bold"))


# ======================= 포스트잇 =======================
class Note:
    def __init__(self, app, d, editing=False):
        k = app.k
        self.app, self.d, self.k = app, d, k
        self.WIN = int(260 * k)
        self.EW, self.EH = int(190 * k), int(160 * k)
        self.mode = "stuck"
        self.busy = False
        self.font = tkfont.Font(family=FONT, size=-round(14 * k))
        self.lines = []

        w = tk.Toplevel(app.root)
        self.win = w
        w.overrideredirect(True)
        set_transparent(w)
        w.configure(bg=TRANS)
        self.cv = tk.Canvas(w, width=self.WIN, height=self.WIN, bg=TRANS, highlightthickness=0)
        self._build_editor()

        self.cv.tag_bind("pin", "<Button-1>", lambda e: self.pull_pin())
        self.cv.tag_bind("pin", "<Enter>", lambda e: self.cv.config(cursor="hand2"))
        self.cv.tag_bind("pin", "<Leave>", lambda e: self.cv.config(cursor=""))
        self.cv.tag_bind("paper", "<ButtonPress-1>", self._press)
        self.cv.tag_bind("paper", "<B1-Motion>", self._motion)
        self.cv.tag_bind("paper", "<ButtonRelease-1>", self._release)

        if editing:
            self.enter_edit()
        else:
            self.show_stuck()

    # ---------- 색 ----------
    def colors(self):
        return PASTELS[self.d.get("color", 0) % len(PASTELS)]

    # ---------- 편집 화면 (평평한 직사각형) ----------
    def _build_editor(self):
        k = self.k
        front, edge = self.colors()
        self.ef = tk.Frame(self.win, bg=front, highlightbackground=edge, highlightthickness=2)
        self.head = tk.Frame(self.ef, bg=edge, height=int(26 * k))
        self.head.pack(fill="x")
        self.head.pack_propagate(False)
        title = tk.Label(self.head, text="메모", bg=edge, fg="#4A4A4A", font=(FONT, -round(12 * k), "bold"))
        title.pack(side="left", padx=8)
        btn = tk.Label(self.head, text="붙이기", bg="#EF6C6C", fg="#FFFFFF", cursor="hand2",
                       font=(FONT, -round(12 * k), "bold"), padx=int(8 * k))
        btn.pack(side="right", padx=4, pady=3)
        btn.bind("<Button-1>", lambda e: self.stick())
        for wd in (self.head, title):
            wd.bind("<Button-1>", self._hpress)
            wd.bind("<B1-Motion>", self._hmove)
        self.text = tk.Text(self.ef, wrap="word", font=self.font, bg=front, fg="#333333", relief="flat",
                            bd=0, padx=8, pady=6, undo=True, insertbackground="#333333", highlightthickness=0)
        self.text.pack(fill="both", expand=True)
        self.text.bind("<Button-1>", lambda e: self.text.focus_force())
        self.text.bind("<Control-Return>", lambda e: (self.stick(), "break")[1])
        self.text.bind("<Escape>", lambda e: (self.stick(), "break")[1])
        self.text.bind("<KeyRelease>", lambda e: self._autosave())
        self._save_job = None

    def _autosave(self):
        if self._save_job:
            self.win.after_cancel(self._save_job)
        self._save_job = self.win.after(800, self.app.save_notes)

    def _hpress(self, e):
        self._ox, self._oy = e.x_root - self.win.winfo_x(), e.y_root - self.win.winfo_y()

    def _hmove(self, e):
        self.win.geometry("+%d+%d" % (e.x_root - self._ox, e.y_root - self._oy))

    def enter_edit(self):
        self.mode = "edit"
        d = self.d
        sw, sh_ = SCREEN
        x = int(max(0, min(sw - self.EW, d["cx"] - self.EW / 2)))
        y = int(max(0, min(sh_ - self.EH - 60, d["cy"] - self.EH / 2)))
        self.cv.pack_forget()
        self.ef.pack(fill="both", expand=True)
        self.text.delete("1.0", "end")
        self.text.insert("1.0", d.get("text", ""))
        self.win.geometry("%dx%d+%d+%d" % (self.EW, self.EH, x, y))
        self.win.lift()
        self.text.focus_force()

    def stick(self):
        if self.mode != "edit":
            return
        d = self.d
        d["text"] = self.text.get("1.0", "end-1c").rstrip()
        sw, sh_ = SCREEN
        cx = self.win.winfo_x() + self.EW / 2
        cy = self.win.winfo_y() + self.EH / 2
        d["cx"] = int(max(100 * self.k, min(sw - 100 * self.k, cx)))
        d["cy"] = int(max(90 * self.k, min(sh_ - 100 * self.k, cy)))
        self.ef.pack_forget()
        self.show_stuck(anim=True)
        self.app.save_notes()

    # ---------- 붙은 상태 (기울어진 종이) ----------
    def wrap(self, text):
        k = self.k
        maxw = (150 - 24) * k
        lines = []
        for para in text.split("\n"):
            cur = ""
            for ch in para:
                if cur and self.font.measure(cur + ch) > maxw:
                    lines.append(cur)
                    cur = ch
                else:
                    cur += ch
            lines.append(cur)
        ls = self.font.metrics("linespace")
        maxl = max(1, int((128 - 36) * k / ls))
        if len(lines) > maxl:
            lines = lines[:maxl]
            lines[-1] = lines[-1][:-1] + "…"
        return lines

    def show_stuck(self, anim=False):
        self.mode = "stuck"
        d = self.d
        self.cv.pack()
        self.win.geometry("%dx%d+%d+%d" % (self.WIN, self.WIN, int(d["cx"] - self.WIN / 2), int(d["cy"] - self.WIN / 2)))
        self.lines = self.wrap(d.get("text", ""))
        if anim:
            self.busy = True
            self._stick_anim(0)
        else:
            self.draw(d["tilt"])

    def _stick_anim(self, i):
        n = 7
        if i >= n:
            self.busy = False
            self.draw(self.d["tilt"])
            return
        p = 1 - i / n
        self.draw(self.d["tilt"] + 7 * p * math.sin(i * 1.3), pin_dy=-28 * p * p, pin_r=1 + 0.7 * p)
        self.win.after(35, lambda: self._stick_anim(i + 1))

    def draw(self, theta, pin_dy=0.0, pin_dx=0.0, pin_r=1.0, show_pin=True):
        cv, k = self.cv, self.k
        cv.delete("all")
        front, edge = self.colors()
        back = mix(front, "#FFFFFF", 0.6)
        th = math.radians(theta)
        c, s = math.cos(th), math.sin(th)
        m = self.WIN / 2

        def R(dx, dy, ox=0.0, oy=0.0):
            dx, dy = dx * k, dy * k
            return (m + dx * c + dy * s + ox, m - dx * s + dy * c + oy)

        def flat(pts, ox=0.0, oy=0.0):
            return [v for p in pts for v in R(p[0], p[1], ox, oy)]

        hw, hh, cut = 75, 64, 22
        outline = [(-hw, -hh), (hw, -hh), (hw, hh - cut), (hw - cut, hh), (-hw, hh)]
        # 그림자
        cv.create_polygon(flat(outline, 3.5 * k, 5 * k), fill="#000000", outline="", stipple="gray25", tags="sh")
        # 종이
        cv.create_polygon(flat(outline), fill=front, outline=edge, tags="paper")
        # 접착면 띠
        cv.create_polygon(flat([(-hw, -hh), (hw, -hh), (hw, -hh + 15), (-hw, -hh + 15)]),
                          fill=mix(front, "#000000", 0.05), outline="", tags="paper")
        # 글씨
        if self.lines:
            x, y = R(-hw + 12, -hh + 26)
            kw = dict(text="\n".join(self.lines), anchor="nw", font=self.font, fill="#3A3A3A", tags="paper")
            try:
                cv.create_text(x, y, angle=theta, **kw)
            except tk.TclError:
                cv.create_text(x, y, **kw)
        # 접힌 모서리 (종이 안쪽면이 보임)
        A, B, D = (hw, hh - cut), (hw - cut, hh), (hw - cut, hh - cut)
        cv.create_polygon(flat([A, B, D], 1.5 * k, 2.5 * k), fill="#000000", outline="", stipple="gray25", tags="sh")
        cv.create_polygon(flat([A, B, D]), fill=back, outline=edge, tags="paper")
        cv.create_line(flat([(hw - cut + 5, hh - cut + 11), (hw - cut + 11, hh - cut + 5)]),
                       fill=mix(back, "#000000", 0.08), width=max(1, round(k)), tags="paper")
        # 빨간 핀
        if show_pin:
            px, py = R(0, -hh + 13, pin_dx * k, pin_dy * k)
            r = 7 * k * pin_r
            if pin_dy == 0:
                cv.create_oval(px - r + 2 * k, py - r + 3 * k, px + r + 2 * k, py + r + 3 * k,
                               fill="#000000", outline="", stipple="gray50", tags="sh")
            cv.create_oval(px - r, py - r, px + r, py + r, fill="#C62828", outline="#8E1B1B", tags="pin")
            r2 = r * 0.72
            cv.create_oval(px - r2, py - r2, px + r2, py + r2, fill="#EF5350", outline="", tags="pin")
            r3 = r * 0.3
            cv.create_oval(px - r * 0.45 - r3, py - r * 0.45 - r3, px - r * 0.45 + r3, py - r * 0.45 + r3,
                           fill="#FFCDD2", outline="", tags="pin")

    # ---------- 드래그 / 클릭 ----------
    def _press(self, e):
        if self.busy:
            return
        self._ox, self._oy = e.x_root - self.win.winfo_x(), e.y_root - self.win.winfo_y()
        self._start = (e.x_root, e.y_root)
        self._moved = False

    def _motion(self, e):
        if self.busy:
            return
        if abs(e.x_root - self._start[0]) + abs(e.y_root - self._start[1]) > 5:
            self._moved = True
        if self._moved:
            self.win.geometry("+%d+%d" % (e.x_root - self._ox, e.y_root - self._oy))

    def _release(self, e):
        if self.busy:
            return
        if self._moved:
            self.d["cx"] = int(self.win.winfo_x() + self.WIN / 2)
            self.d["cy"] = int(self.win.winfo_y() + self.WIN / 2)
            self.app.save_notes()
        else:
            self.enter_edit()

    # ---------- 핀 뽑기 -> 종이가 흩날리며 떨어짐 ----------
    def pull_pin(self):
        if self.busy or self.mode != "stuck":
            return
        self.busy = True
        self.mode = "fall"
        if self in self.app.notes:
            self.app.notes.remove(self)
        self.app.save_notes()
        self._pin_anim(0)

    def _pin_anim(self, i):
        n = 9
        if i < n:
            self.draw(self.d["tilt"] + i * 0.6, pin_dy=-5 * i - 0.7 * i * i, pin_dx=i * 1.4, pin_r=1 + i * 0.1)
            self.win.after(30, lambda: self._pin_anim(i + 1))
        else:
            self.fx0 = float(self.d["cx"])
            self.fy = float(self.d["cy"])
            self.vy = 0.0
            self.ph = 0.0
            self.ft = 0
            self.sw = random.choice([-1, 1])
            self._fall()

    def _fall(self):
        k = self.k
        self.ft += 1
        self.ph += 0.12
        self.vy = min(self.vy + 0.3 * k, 5.4 * k)
        self.fy += self.vy * (0.45 + 0.55 * abs(math.cos(self.ph)))
        ramp = min(1.0, self.ft / 18)
        fx = self.fx0 + self.sw * 60 * k * ramp * math.sin(self.ph)
        theta = self.d["tilt"] * (1 - ramp) + self.sw * 30 * ramp * math.cos(self.ph)
        self.win.geometry("+%d+%d" % (int(fx - self.WIN / 2), int(self.fy - self.WIN / 2)))
        self.draw(theta, show_pin=False)
        if self.fy - 80 * k > SCREEN[1]:
            self.win.destroy()
            return
        self.win.after(33, self._fall)

    def snapshot(self):
        if self.mode == "edit":
            self.d["text"] = self.text.get("1.0", "end-1c")
            self.d["cx"] = int(self.win.winfo_x() + self.EW / 2)
            self.d["cy"] = int(self.win.winfo_y() + self.EH / 2)
        return self.d


# ======================= 고양이 =======================
class Pet:
    def __init__(self, app):
        self.app = app
        self.root = app.root
        k = app.k
        self.S = SCALE * k
        self.W_l, self.PAD = 86, 12
        self.H_l = 52 + self.PAD
        self.Wp, self.Hp = int(self.W_l * self.S), int(self.H_l * self.S)

        self.win = tk.Toplevel(self.root)
        self.win.overrideredirect(True)
        self.win.attributes("-topmost", True)
        set_transparent(self.win)
        self.win.configure(bg=TRANS)
        self.cv = tk.Canvas(self.win, width=self.Wp, height=self.Hp, bg=TRANS, highlightthickness=0, cursor="hand2")
        self.cv.pack()

        last = app.settings.get("last_breed")
        self.b = random.choice([b for b in BREEDS if b["name"] != last])
        app.settings["last_breed"] = self.b["name"]
        app.save_settings()

        l, t, r, bm = work_area()
        lo, hi = int(l + 0.15 * (r - l)), int(l + 0.85 * (r - l) - self.Wp)
        self.home_x = random.randint(lo, max(lo, hi))
        self.x = float(self.home_x)
        self.dir = random.choice([-1, 1])
        self.bubble = None
        self.bubble_job = None
        self.last_geo = None
        self.last_react = None
        self.was_sleep = False
        self.next_fish = time.time() + random.randint(FISH_MINUTES[0] * 60, FISH_MINUTES[1] * 60)

        self.menu = tk.Menu(self.win, tearoff=0, font=(FONT, 10))
        self.menu.add_command(label="응원 한마디", command=lambda: self.react("aegyo"))
        self.menu.add_command(label="오늘 할 일 보기", command=self.say_todo)
        self.menu.add_command(label="생선 주기", command=self.start_fish)
        self.menu.add_command(label="재우기", command=self.sleep_now)
        self.menu.add_separator()
        self.menu.add_command(label="새 포스트잇", command=app.new_note)
        self.menu.add_separator()
        self.menu.add_command(label="고양이 바꾸기", command=self.next_breed)
        self.menu.add_command(label="응원 문구 편집", command=lambda: self._open(QUOTES_FILE))
        self.menu.add_command(label="할 일 편집", command=lambda: self._open(TODO_FILE))
        self.menu.add_separator()
        self.menu.add_command(label="종료", command=app.quit)

        self.cv.bind("<Button-1>", lambda e: self.on_click())
        self.cv.bind("<Button-3>", lambda e: self.menu.tk_popup(e.x_root, e.y_root))

        self.set_state("idle", 90)
        self.tick()

    # ---------- 상태 ----------
    def set_state(self, st, dur=None):
        self.state, self.t, self.dur = st, 0, dur

    def _open(self, path):
        try:
            os.startfile(path)
        except Exception:
            pass

    def next_breed(self):
        i = [b["name"] for b in BREEDS].index(self.b["name"])
        self.b = BREEDS[(i + 1) % len(BREEDS)]

    def sleep_now(self):
        if self.state in ("walk_out", "away", "walk_in", "eat"):
            return
        self.close_bubble()
        self.set_state("sleep", random.randint(500, 1100))

    def start_fish(self):
        l, t, r, b = work_area()
        self.close_bubble()
        self.next_fish = time.time() + random.randint(FISH_MINUTES[0] * 60, FISH_MINUTES[1] * 60)
        self.dir = -1 if self.x + self.Wp / 2 < (l + r) / 2 else 1
        self.set_state("walk_out")

    def next_state(self):
        st = self.state
        rnd = random.randint
        if st in ("idle", "groom") and time.time() >= self.next_fish:
            return self.start_fish()
        if st == "sleep":
            self.set_state("idle", rnd(60, 160))
        elif st == "eat":
            self.set_state("groom", 70)
        elif st in ("aegyo", "annoyed", "scratch"):
            if self.was_sleep and random.random() < 0.6:
                self.set_state("sleep", rnd(500, 1100))
            else:
                self.set_state("idle", rnd(60, 140))
        elif st == "idle":
            r = random.random()
            if r < 0.62:
                self.set_state("sleep", rnd(600, 1500))
            elif r < 0.82:
                self.set_state("groom", 70)
            else:
                self.set_state("idle", rnd(100, 200))
        else:
            self.set_state("idle", rnd(60, 160))

    # ---------- 클릭 반응 ----------
    def on_click(self):
        st = self.state
        if st in ("walk_out", "away", "walk_in"):
            self.say(random.choice(BUSY_LINES))
            return
        if st == "eat":
            self.say(BUSY_LINES[1])
            return
        self.was_sleep = st == "sleep"
        kinds = ["aegyo", "annoyed", "scratch"]
        w = [2, 4, 3] if self.was_sleep else [4, 2, 3]
        for _ in range(5):
            pick = random.choices(kinds, w)[0]
            if pick != self.last_react:
                break
        self.react(pick)

    def react(self, kind):
        self.last_react = kind
        if kind == "aegyo":
            self.say(random.choice(read_lines(QUOTES_FILE) or DEFAULT_QUOTES), 6500)
            self.set_state("aegyo", 90)
        elif kind == "annoyed":
            msg = random.choice(WAKE_LINES if self.was_sleep else ANNOYED_LINES)
            todos = read_lines(TODO_FILE)
            if todos and random.random() < 0.5:
                msg += "\n\n그럴 시간에 할 일이나 해라옹\n☐ " + random.choice(todos)
            self.say(msg, 6000)
            self.set_state("annoyed", 70)
        else:
            self.say(random.choice(SCRATCH_LINES), 3500)
            self.set_state("scratch", 52)

    def say_todo(self):
        todos = read_lines(TODO_FILE)
        if todos:
            self.say("오늘 할 일이다옹\n" + "\n".join("☐ " + t for t in todos[:6]), 9000)
        else:
            self.say("할 일이 비어 있다옹. 메뉴에서 '할 일 편집'을 눌러보라옹!")

    def greet(self):
        todos = read_lines(TODO_FILE)
        msg = "안녕하냥! 오늘도 같이 힘내보자옹 ♥"
        if todos:
            msg += "\n\n오늘 할 일\n" + "\n".join("☐ " + t for t in todos[:3])
        self.say(msg, 8000)

    # ---------- 말풍선 ----------
    def say(self, text, ms=6000):
        self.close_bubble()
        k = self.app.k
        b = tk.Toplevel(self.root)
        b.overrideredirect(True)
        b.attributes("-topmost", True)
        set_transparent(b)
        b.configure(bg=TRANS)
        fr = tk.Frame(b, bg="#FFFFFF", highlightbackground="#F5A623", highlightthickness=2)
        fr.pack()
        tk.Label(fr, text=text, bg="#FFFFFF", fg="#333333", font=(FONT, -round(14 * k)),
                 wraplength=int(230 * k), justify="left", padx=int(11 * k), pady=int(8 * k)).pack()
        tk.Label(b, text="▼", fg="#F5A623", bg=TRANS, font=(FONT, -round(12 * k)), pady=0).pack()
        b.update_idletasks()
        w, h = b.winfo_reqwidth(), b.winfo_reqheight()
        l, t, r, bm = work_area()
        cx = self.win.winfo_x() + self.Wp / 2
        x = int(min(max(cx - w / 2, l), r - w))
        y = int(self.win.winfo_y() + 8 * self.S - h)
        if y < t:
            y = t
        b.geometry("+%d+%d" % (x, y))
        for wd in (b, fr):
            wd.bind("<Button-1>", lambda e: self.close_bubble())
        self.bubble = b
        self.bubble_job = self.root.after(ms, self.close_bubble)

    def close_bubble(self):
        if self.bubble_job:
            self.root.after_cancel(self.bubble_job)
            self.bubble_job = None
        if self.bubble is not None:
            try:
                self.bubble.destroy()
            except Exception:
                pass
            self.bubble = None

    # ---------- 매 프레임 ----------
    def tick(self):
        l, t, r, b = work_area()
        self.t += 1
        st = self.state
        sp = 7 * self.app.k
        if st == "walk_out":
            self.x += self.dir * sp
            if self.x < l - self.Wp - 5 or self.x > r + 5:
                self.set_state("away", 45)
        elif st == "away":
            if self.t >= self.dur:
                self.dir = -self.dir
                self.x = float(l - self.Wp if self.dir > 0 else r)
                self.set_state("walk_in")
        elif st == "walk_in":
            self.x += self.dir * sp
            if (self.dir > 0 and self.x >= self.home_x) or (self.dir < 0 and self.x <= self.home_x):
                self.x = float(self.home_x)
                self.say(random.choice(FISH_LINES), 3500)
                self.set_state("eat", 260)
        elif self.dur is not None and self.t >= self.dur:
            self.next_state()

        if self.state != "away":
            self.render()
        self.place(b)
        self.root.after(FRAME_MS, self.tick)

    def place(self, bottom):
        y = int(bottom - self.Hp + 2 * self.S)
        geo = "%dx%d+%d+%d" % (self.Wp, self.Hp, int(self.x), y)
        if geo != self.last_geo:
            self.win.geometry(geo)
            self.last_geo = geo
        if self.t % 80 == 0:
            self.win.attributes("-topmost", True)
            self.win.lift()

    def render(self):
        st, t, b = self.state, self.t, self.b
        flip = self.dir < 0
        ox = 0
        if st == "sleep":
            fx = []
            for i in range(3):
                p = ((t * 0.45 + i * 13) % 39) / 39
                fx.append((52 + p * 12, 25 - p * 20, "z" if i % 2 else "Z", "#7F8FD0", 5 + p * 5))
            o = art_sleep(b, math.sin(t * 0.09), math.sin(t * 0.05), fx)
        elif st in ("walk_out", "walk_in"):
            o = art_walk(b, (t // 3) % 2, fish=(st == "walk_in"), tailf=math.sin(t * 0.3))
        elif st == "eat":
            frac = max(0.0, 1 - t / (self.dur * 0.9))
            o = art_eat(b, 1 if (t // 6) % 2 else 0, frac)
        else:
            ox = 10
            kw = {}
            if st == "idle":
                kw = dict(face="blink" if (t % 110) < 3 else "open", swing=math.sin(t * 0.07))
            elif st == "groom":
                kw = dict(face="happy", paw="groom", pawf=(t // 5) % 2, swing=math.sin(t * 0.07))
            elif st == "aegyo":
                fx = []
                for i in range(3):
                    p = ((t * 0.6 + i * 14) % 42) / 42
                    fx.append((38 + i * 7 + 3 * math.sin(p * 6), 7 - p * 14, "♥", "#FF6B8B", 6 + 3 * (1 - p)))
                kw = dict(face="happy", blush=True, hdy=-1.3 * abs(math.sin(t * 0.35)), swing=math.sin(t * 0.5), fx=fx)
            elif st == "annoyed":
                kw = dict(face="angry", ears="flat", mouth="open" if (t // 5) % 2 == 0 else "none",
                          hdx=1.0 if (t // 2) % 2 else -1.0, swing=math.sin(t * 0.9))
            elif st == "scratch":
                kw = dict(face="angry", ears="flat", mouth="open", paw="swipe", pawf=(t // 4) % 2, swing=math.sin(t * 0.6))
            o = art_sit(b, **kw)
        paint(self.cv, o, self.S, self.Wp, flip, ox, self.PAD)


# ======================= 앱 =======================
class App:
    def __init__(self):
        enable_dpi_awareness()
        ensure_files()
        self.root = tk.Tk()
        self.root.withdraw()
        self.root.report_callback_exception = lambda *a: log_error(a)
        SCREEN[0], SCREEN[1] = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        self.k = max(1.0, min(3.0, self.root.winfo_fpixels("1i") / 96.0))
        self.settings = load_json(SETTINGS_FILE, {})
        self.notes = []
        self.load_notes()
        self.pet = Pet(self)
        self.root.after(2500, self.pet.greet)

    def load_notes(self):
        data = load_json(NOTES_FILE, None)
        first = data is None
        if first:
            data = [{"cx": 160, "cy": 150, "color": 0, "tilt": 3.5,
                     "text": "포스트잇이다옹!\n· 클릭하면 수정\n· 빨간 핀을 뽑으면\n  종이가 떨어진다옹"}]
            self.settings["note_counter"] = 1
            self.save_settings()
        for d in data:
            if "cx" not in d:  # 이전 버전 호환
                d["cx"] = d.get("x", 100) + 115
                d["cy"] = d.get("y", 100) + 105
            d.setdefault("tilt", random.choice([-1, 1]) * random.uniform(2.5, 5.0))
            d["color"] = d.get("color", 0) % len(PASTELS)
            self.notes.append(Note(self, d))
        if first:
            self.save_notes()

    def new_note(self):
        n = self.settings.get("note_counter", len(self.notes))
        self.settings["note_counter"] = n + 1
        self.save_settings()
        sw, sh_ = SCREEN
        d = {"cx": int(sw * 0.5 + random.randint(-220, 220)), "cy": int(sh_ * 0.38 + random.randint(-90, 90)),
             "text": "", "color": n % len(PASTELS),
             "tilt": random.choice([-1, 1]) * random.uniform(2.5, 5.0)}
        note = Note(self, d, editing=True)
        self.notes.append(note)
        self.save_notes()

    def save_notes(self):
        save_json(NOTES_FILE, [n.snapshot() for n in self.notes])

    def save_settings(self):
        save_json(SETTINGS_FILE, self.settings)

    def quit(self):
        self.save_notes()
        self.root.destroy()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    try:
        App().run()
    except Exception:
        log_error()
