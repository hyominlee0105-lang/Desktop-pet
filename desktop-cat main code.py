# -*- coding: utf-8 -*-
import tkinter as tk
import tkinter.font as tkfont
import ctypes
import json
import math
import os
import random
import time

SCALE = 1.05
FISH_MINUTES = (8, 14)
FRAME_MS = 33
FONT_CANDIDATES = ("Noto Sans KR", "NanumGothic", "맑은 고딕")
TRANS = "#010101"

BASE_DIR = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
APP_DIR = os.environ.get("PET_DIR") or os.path.join(os.path.expanduser("~"), "Documents", "MotivationPet")
os.makedirs(APP_DIR, exist_ok=True)

ASSETS_CANDIDATES = [
    os.path.join(BASE_DIR, "assets"),
    os.path.join(APP_DIR, "assets"),
]

NOTES_FILE = os.path.join(APP_DIR, "notes.json")
QUOTES_FILE = os.path.join(APP_DIR, "quotes.txt")
TODO_FILE = os.path.join(APP_DIR, "todo.txt")
SETTINGS_FILE = os.path.join(APP_DIR, "settings.json")

PASTELS = [
    ("#FFF2A6", "#E2CC62"),
    ("#FFD3E0", "#E5A3BA"),
    ("#D8F5C6", "#A2CF86"),
    ("#D2E9FF", "#8FBBE6"),
    ("#E6DAFF", "#B8A5E8"),
    ("#FFE3C7", "#E8BC8C"),
    ("#CFF5EE", "#8DD1C4"),
]

SCREEN = [1920, 1080]
ACTIVE_FONT = "맑은 고딕"


def pick_font(root):
    global ACTIVE_FONT
    try:
        available = set(tkfont.families(root))
        for name in FONT_CANDIDATES:
            if name in available:
                ACTIVE_FONT = name
                return name
    except Exception:
        pass
    ACTIVE_FONT = "맑은 고딕"
    return ACTIVE_FONT


def enable_dpi_awareness():
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def work_area():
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
     if not os.path.exists(TODO_FILE):
        with open(TODO_FILE, "w", encoding="utf-8") as f:
            f.write("수급자 업무수행일지 작성\n한문 단어 복습")


def _rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def mix(c1, c2, t):
    a, b = _rgb(c1), _rgb(c2)
    return "#%02x%02x%02x" % tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def lit(c, f):
    return mix(c, "#ffffff", f) if f >= 0 else mix(c, "#000000", -f)


def round_rect_pts(x0, y0, x1, y1, r, seg=5):
    r = max(1.0, min(r, (x1 - x0) / 2.0, (y1 - y0) / 2.0))
    pts = []
    corners = [
        (x1 - r, y0 + r, -math.pi / 2, 0.0),
        (x1 - r, y1 - r, 0.0, math.pi / 2),
        (x0 + r, y1 - r, math.pi / 2, math.pi),
        (x0 + r, y0 + r, math.pi, 1.5 * math.pi),
    ]
    for cx, cy, a0, a1 in corners:
        for i in range(seg + 1):
            a = a0 + (a1 - a0) * (i / seg)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


EAR_IN = "#F5A3B5"
NOSE = "#E57E93"
DARK = "#1E1F26"
WHISK = "#6D707B"
EYE = "#14151C"
GRAY_EAR = "#7D7A8C"

BREEDS = [
    dict(name="치즈냥", code="cheese", muz="#EFE6DA", kind="tabby", body="#EE9A3E", belly="#FFE0B2", mark="#BD651E", eye="#191B22"),
    dict(name="삼색냥", code="calico", muz="#FFFFFF", kind="calico", body="#F7F1E7", belly="#FFFFFF", o="#E98F36", k="#37353C", eye="#191B22"),
    dict(name="고등어냥", code="tabby", muz="#E3E8EE", kind="tabby", body="#8B97A6", belly="#DCE2E8", mark="#46505C", eye="#191B22"),
    dict(name="샴냥", code="siamese", muz="#EDE0CA", kind="siamese", body="#F0E1C6", belly="#FAF2E3", point="#574335", eye="#2C6FA3"),
    dict(name="러시안블루", code="blue", muz="#B7C4D1", kind="plain", body="#768CA4", belly="#A7B8CA", eye="#2E7D46"),
    dict(name="턱시도냥", code="tux", muz="#FFFFFF", kind="tux", body="#363842", belly="#FFFFFF", eye="#20222A"),
    dict(name="까망이", code="black", muz="#525460", kind="plain", body="#2D2F38", belly="#424552", eye="#23252E"),
]


class SpriteBank:
    def __init__(self, target_w, target_h):
        self.target_w = max(32, int(target_w))
        self.target_h = max(32, int(target_h))
        self._cache = {}
        self._missing = set()

    def _find_file(self, names):
        for folder in ASSETS_CANDIDATES:
            if not os.path.isdir(folder):
                continue
            for nm in names:
                p = os.path.join(folder, nm)
                if os.path.isfile(p):
                    return p
        return None

    def get(self, breed_code, pose_key):
        key = (breed_code, pose_key, self.target_w, self.target_h)
        if key in self._cache:
            return self._cache[key]
        if key in self._missing:
            return None

        candidates = [
            f"{breed_code}_{pose_key}.png",
            f"{pose_key}_{breed_code}.png",
            f"{pose_key}.png",
        ]
        path = self._find_file(candidates)
        if not path:
            self._missing.add(key)
            return None

        try:
            img = tk.PhotoImage(file=path)
            w, h = img.width(), img.height()
            if w > 0 and h > 0:
                scale = min(self.target_w / w, self.target_h / h)
                new_w = max(1, int(w * scale))
                new_h = max(1, int(h * scale))
                if new_w < w and new_h < h:
                    # 부드러운 축소를 위해 PIL이 있으면 리사이즈 사용
                    try:
                        import importlib
                        Image = importlib.import_module("PIL.Image")
                        ImageTk = importlib.import_module("PIL.ImageTk")
                        pil_im = Image.open(path).convert("RGBA").resize((new_w, new_h), Image.Resampling.LANCZOS)
                        tk_im = ImageTk.PhotoImage(pil_im)
                        self._cache[key] = tk_im
                        return tk_im
                    except Exception:
                        pass
            self._cache[key] = img
            return img
        except Exception:
            self._missing.add(key)
            return None


def sh(pts, dx=0.0, dy=0.0):
    return [(x + dx, y + dy) for x, y in pts]


def mir(pts):
    return [(64 - x, y) for x, y in pts]


class Ops:
    def __init__(self):
        self.items = []

    def facet(self, pts, fill, edge=None):
        self.items.append(("p", list(pts), fill, edge if edge else fill))

    def poly(self, pts, fill):
        self.facet(pts, fill, fill)

    def line(self, pts, color, w=1.0):
        self.items.append(("l", list(pts), color, w))

    def text(self, x, y, s, color, size):
        self.items.append(("t", (x, y), s, color, size))

    def fan(self, c, ring, base, shades):
        n = len(ring)
        for i in range(n):
            col = lit(base, shades[i])
            self.facet([c, ring[i], ring[(i + 1) % n]], col, col)

    def tube(self, pts, width, colors):
        for i in range(len(pts) - 1):
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]
            dx, dy = x1 - x0, y1 - y0
            L = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / L * width / 2, dx / L * width / 2
            ex, ey = dx / L * 0.75, dy / L * 0.75
            col = colors[i % len(colors)]
            self.facet([(x0 - ex + nx, y0 - ey + ny), (x1 + ex + nx, y1 + ey + ny),
                        (x1 + ex - nx, y1 + ey - ny), (x0 - ex - nx, y0 - ey - ny)], col, col)
        self.cap(pts[-1], width / 2, colors[(len(pts) - 2) % len(colors)])

    def cap(self, p, r, color):
        self.facet([(p[0] + r * math.cos(a), p[1] + r * math.sin(a)) for a in
                    [i * math.pi / 3 + 0.5 for i in range(6)]], color, color)

    def add(self, other):
        self.items.extend(other.items)


def xf(src, ang=0.0, dx=0.0, dy=0.0, pivot=(32.0, 32.0), sc=1.0):
    a = math.radians(ang)
    c, s_ = math.cos(a), math.sin(a)
    px, py = pivot
    out = Ops()
    for it in src.items:
        if it[0] in ("p", "l"):
            pts = []
            for x, y in it[1]:
                x, y = (x - px) * sc, (y - py) * sc
                pts.append((px + x * c - y * s_ + dx, py + x * s_ + y * c + dy))
            out.items.append((it[0], pts, it[2], it[3]))
        else:
            x, y = it[1]
            x, y = (x - px) * sc, (y - py) * sc
            nx, ny = px + x * c - y * s_ + dx, py + x * s_ + y * c + dy
            out.items.append((it[0], (nx, ny), it[2], max(4.0, it[3] * sc)))
    return out


def _lowpoly_eye(cx, cy, face):
    out = []
    if face == "happy":
        out.append(("l", [(cx - 4.6, cy + 1.8), (cx - 1.5, cy - 2.2), (cx + 1.6, cy - 2.2), (cx + 4.6, cy + 1.8)],
                    EYE, 2.4))
        return out
    if face == "blink":
        out.append(("l", [(cx - 4.4, cy + 0.4), (cx + 4.4, cy + 0.4)], EYE, 2.4))
        return out
    if face == "sleep":
        out.append(("l", [(cx - 4.2, cy - 0.6), (cx, cy + 2.5), (cx + 4.2, cy - 0.6)], EYE, 2.2))
        return out

    r = 5.4
    if face == "angry":
        pts = [(cx - r, cy - 2.2), (cx + 1.5, cy - 0.4), (cx + r, cy + 0.6),
               (cx + r * 0.7, cy + r * 0.85), (cx, cy + r), (cx - r * 0.75, cy + r * 0.85)]
    else:
        pts = [(cx - r * 0.7, cy - r * 0.8), (cx, cy - r), (cx + r * 0.75, cy - r * 0.8),
               (cx + r, cy), (cx + r * 0.72, cy + r * 0.82), (cx, cy + r),
               (cx - r * 0.72, cy + r * 0.82), (cx - r, cy)]

    top_col = lit(EYE, 0.14)
    bot_col = EYE
    out.append(("p", [pts[0], pts[1], pts[2], (cx, cy)], top_col, top_col))
    out.append(("p", [pts[2], pts[3], pts[4], pts[5], pts[6], pts[7], pts[0], (cx, cy)], bot_col, bot_col))

    h1 = [(cx - 3.3, cy - 3.4), (cx - 0.6, cy - 3.4), (cx - 0.6, cy - 0.7), (cx - 3.3, cy - 0.7)]
    h2 = [(cx + 1.2, cy + 1.2), (cx + 3.0, cy + 1.2), (cx + 3.0, cy + 3.0), (cx + 1.2, cy + 3.0)]
    out.append(("p", h1, "#FFFFFF", "#FFFFFF"))
    out.append(("p", h2, "#E8EEFF", "#E8EEFF"))
    return out


def head_ops(b, face="open", mouth="none", blush=False):
    o = Ops()
    base, kind, muz = b["body"], b["kind"], b["muz"]
    lt, ct, rt = (13.0, 7.0), (32.0, 9.5), (51.0, 7.0)
    lm, lcm, cm, rcm, rm = (10.0, 18.0), (22.0, 17.0), (32.0, 18.0), (42.0, 17.0), (54.0, 18.0)
    lb, chin, rb = (19.0, 31.0), (32.0, 32.5), (45.0, 31.0)

    o.facet([lt, ct, lcm, lm], lit(base, 0.18))
    o.facet([ct, rt, rm, rcm], lit(base, -0.05))
    o.facet([ct, rcm, cm, lcm], lit(base, 0.06))
    o.facet([lm, lcm, lb], lit(base, 0.08))
    o.facet([lcm, cm, chin, lb], lit(base, -0.02))
    o.facet([cm, rcm, rb, chin], lit(base, -0.14))
    o.facet([rcm, rm, rb], lit(base, -0.22))

    tip = b["point"] if kind == "siamese" else GRAY_EAR
    le_tip, le_l, le_r = (7.5, 3.5), (15.0, 8.5), (11.5, 14.5)
    o.facet([le_tip, le_l, le_r], lit(tip, 0.12))
    o.facet([le_tip, le_r, (14.5, 13.5)], lit(tip, -0.10))
    o.facet([(9.3, 6.2), (13.5, 9.2), (11.5, 12.6)], EAR_IN)

    re_tip, re_l, re_r = (56.5, 3.5), (52.5, 14.5), (49.0, 8.5)
    o.facet([re_tip, re_r, re_l], lit(tip, -0.08))
    o.facet([re_tip, (49.5, 13.5), re_l], lit(tip, -0.24))
    o.facet([(54.7, 6.2), (52.5, 12.6), (50.5, 9.2)], lit(EAR_IN, -0.12))

    if kind == "tabby":
        o.facet([(30.2, 9.5), (33.8, 9.5), (32.0, 16.2)], b["mark"])
        o.facet([(23.0, 8.4), (25.5, 8.7), (24.5, 14.2)], b["mark"])
        o.facet([(38.5, 8.7), (41.0, 8.4), (39.5, 14.2)], b["mark"])
        o.facet([(11.2, 16.2), (17.5, 17.5), (17.2, 19.2), (11.5, 18.2)], b["mark"])
        o.facet([mir((11.2, 16.2)), mir((17.5, 17.5)), mir((17.2, 19.2)), mir((11.5, 18.2))], lit(b["mark"], -0.12))
    elif kind == "calico":
        o.facet([lt, ct, (29.0, 16.0), (16.5, 18.5), lm], lit(b["o"], 0.10))
        o.facet([ct, rt, rm, (45.0, 17.5), (36.0, 15.5)], lit(b["k"], -0.05))

    nose_pt = (32.0, 24.8)
    ml, mr = (22.5, 22.0), (41.5, 22.0)
    o.facet([ml, nose_pt, chin, lb], lit(muz, 0.08))
    o.facet([nose_pt, mr, rb, chin], lit(muz, -0.12))
    o.facet([lcm, rcm, mr, nose_pt, ml], lit(muz, 0.14))
    if kind == "siamese":
        o.facet([ml, rcm, mr, rb, chin, lb], lit(b["point"], 0.05))

    for kind_, pts, c, w in _lowpoly_eye(22.0, 16.0, face):
        pr = mir(pts) if face == "angry" else sh(pts, 20.0, 0.0)
        if kind_ == "p":
            o.facet(pts, c, c)
            o.facet(pr, c, c)
        else:
            o.line(pts, c, w)
            o.line(pr, c, w)

    if blush:
        o.facet([(14.0, 23.2), (19.5, 23.2), (17.0, 27.0)], "#FF9DB0", "#FF9DB0")
        o.facet(mir([(14.0, 23.2), (19.5, 23.2), (17.0, 27.0)]), "#FF8BA3", "#FF8BA3")

    o.facet([(29.6, 22.2), (34.4, 22.2), (32.0, 25.0)], NOSE)
    o.facet([(32.0, 22.2), (34.4, 22.2), (32.0, 25.0)], lit(NOSE, -0.15))
    if mouth == "open":
        o.facet([(29.0, 26.5), (35.0, 26.5), (32.0, 30.8)], "#7A1F2B")
        o.facet([(29.4, 26.5), (31.0, 26.5), (30.2, 28.5)], "#FFFFFF")
        o.facet([(33.0, 26.5), (34.6, 26.5), (33.8, 28.5)], "#FFFFFF")
    else:
        o.line([(32.0, 25.0), (32.0, 27.0)], DARK, 1.2)
        o.line([(28.8, 28.4), (32.0, 27.0), (35.2, 28.4)], DARK, 1.2)

    for ln in ([(21.5, 25.2), (6.5, 22.5)], [(21.5, 27.4), (7.5, 29.0)]):
        o.line(ln, WHISK, 1.1)
        o.line(mir(ln), WHISK, 1.1)
    return o


def _fish(o, x0, y, frac=1.0):
    blue, belly, fin = "#79B6D9", "#DCEEF8", "#5B93B5"
    L = 15.0
    o.facet([(x0 + L, y), (x0 + L + 6.5, y - 5), (x0 + L + 6.5, y + 5)], fin)
    if frac < 0.97:
        o.line([(x0 - 0.5, y), (x0 + L, y)], "#F4F4F4", 1.4)
        for rx in (2.5, 5.5, 8.5, 11.5):
            if x0 + rx < x0 + L * (1 - frac) + 1:
                o.line([(x0 + rx, y - 3), (x0 + rx, y + 3)], "#F4F4F4", 1)
        o.facet([(x0 - 1.5, y), (x0 + 1.5, y - 2.6), (x0 + 1.5, y + 2.6)], "#F4F4F4")
    if frac > 0.04:
        xs = x0 + L * (1 - frac)
        w = min(4.0, (L * frac) / 3)
        top, bot = y - 4, y + 4
        pts = [(xs, y), (xs + w, top), (x0 + L - 5, top), (x0 + L, y), (x0 + L - 5, bot), (xs + w, bot)]
        c = (xs + x0 + L) / 2
        o.fan((c, y), pts, blue, [.16, .04, -.06, -.18, -.04, .08])
        o.facet([pts[5], pts[4], (c, y + 0.5)], belly)
        if frac > 0.9:
            o.facet([(xs + 2.0, y - 2.0), (xs + 4.0, y - 2.0), (xs + 4.0, y), (xs + 2.0, y)], DARK)


def _tail_colors(b):
    base, kind = b["body"], b["kind"]
    if kind == "tabby":
        return [lit(base, 0.04), b["mark"], lit(base, -0.14)]
    if kind == "calico":
        return [b["o"], lit(b["o"], -0.14), b["k"]]
    if kind == "siamese":
        return [lit(b["point"], 0.08), b["point"], lit(b["point"], -0.14)]
    return [lit(base, 0.04), lit(base, -0.12), lit(base, -0.24)]


def _flowers(o):
    stem = "#5FA463"
    for ln in ([(47, 40), (51, 27)], [(47, 40), (47.5, 29.5)], [(47, 40), (55, 30)]):
        o.line(ln, stem, 1.4)
    o.facet([(49, 35), (54, 33), (51, 37.5)], "#7BC47F")
    for cx, cy in ((51, 25), (46.5, 28), (55, 28.5)):
        ring = [(cx + 3.6 * math.cos(a), cy + 3.6 * math.sin(a)) for a in [k * 2 * math.pi / 5 - math.pi / 2 for k in range(5)]]
        o.fan((cx, cy), ring, "#C9A2F0", [.2, .05, -.08, -.14, .08])
        o.facet([(cx - 1.1, cy - 1.1), (cx + 1.1, cy - 1.1), (cx + 1.1, cy + 1.1), (cx - 1.1, cy + 1.1)], "#F6E27F")


def art_cat(b, face="open", mouth="none", blush=False, tilt=0.0, hdx=0.0, hdy=0.0, swing=0.0,
            lpaw=None, rpaw=None, liftl=0.0, liftr=0.0, fish=None, flowers=False, slash=None,
            anger=False, fx=()):
    o = Ops()
    base, belly, kind = b["body"], b["belly"], b["kind"]
    pawc = b["point"] if kind == "siamese" else belly
    limb = b["point"] if kind == "siamese" else lit(base, -0.05)

    o.tube([(42, 47), (50, 47.5), (54, 40), (52 + 3 * swing, 32)], 4.8, _tail_colors(b))

    for x0, lift in ((23.0, liftl), (33.0, liftr)):
        top_y, bot_y = 45.5, 54.0 - lift
        o.facet([(x0 + 1.0, top_y), (x0 + 4.5, top_y), (x0 + 4.2, bot_y), (x0 + 0.2, bot_y)], lit(limb, 0.04))
        o.facet([(x0 + 4.5, top_y), (x0 + 8.0, top_y), (x0 + 7.5, bot_y), (x0 + 4.2, bot_y)], lit(limb, -0.18))
        o.facet([(x0 - 0.3, bot_y - 2.4), (x0 + 4.2, bot_y - 2.4), (x0 + 4.2, bot_y), (x0 - 0.6, bot_y)], pawc)
        o.facet([(x0 + 4.2, bot_y - 2.4), (x0 + 7.8, bot_y - 2.4), (x0 + 8.0, bot_y), (x0 + 4.2, bot_y)], lit(pawc, -0.14))

    bc = (32.0, 40.5)
    o.facet([(21.0, 32.5), (27.5, 32.5), (27.0, 45.0), (23.0, 49.0), (19.0, 42.0)], lit(base, 0.14))
    o.facet([(27.5, 32.5), (36.5, 32.5), (37.0, 45.0), (27.0, 45.0)], lit(belly, 0.02))
    o.facet([(27.0, 45.0), (37.0, 45.0), (41.0, 49.0), (23.0, 49.0)], lit(belly, -0.10))
    o.facet([(36.5, 32.5), (43.0, 32.5), (45.0, 42.0), (41.0, 49.0), (37.0, 45.0)], lit(base, -0.20))
    o.facet([bc, (21.0, 32.5), (27.5, 32.5)], lit(base, 0.18))
    o.facet([bc, (36.5, 32.5), (43.0, 32.5)], lit(base, -0.12))

    if kind == "tabby":
        for p in ([(20.2, 36.2), (25.2, 35.6), (25.2, 38.0), (19.8, 39.0)],
                  [(19.8, 42.0), (24.8, 41.4), (24.8, 44.0), (20.8, 45.0)]):
            o.facet(p, b["mark"])
            o.facet(mir(p), lit(b["mark"], -0.14))
    elif kind == "calico":
        o.facet([(19.0, 42.0), (21.0, 32.5), (27.0, 32.5), (25.0, 44.0), (23.0, 49.0)], lit(b["o"], 0.02))
        o.facet([(43.0, 32.5), (45.0, 42.0), (41.0, 49.0), (37.0, 49.0), (39.0, 38.0)], lit(b["k"], -0.04))

    L0, R0 = (22.0, 34.5), (42.0, 34.5)
    lp = lpaw or (18.5, 47.0)
    rp = rpaw or (45.5, 47.0)
    if fish is not None:
        lp, rp = (35.2, 38.4), (36.8, 43.2)
    o.tube([L0, lp], 5.2, [lit(limb, 0.06)])
    o.tube([R0, rp], 5.2, [lit(limb, -0.14)])
    if fish is not None:
        sub = Ops()
        _fish(sub, 33, 33, fish)
        o.add(xf(sub, ang=70, pivot=(33, 33), sc=0.8))
    o.cap(lp, 3.3, pawc)
    o.cap(rp, 3.3, lit(pawc, -0.12))

    hd = head_ops(b, face, mouth, blush)
    o.add(xf(hd, ang=tilt, dx=hdx, dy=hdy, pivot=(32.0, 34.0)))

    if flowers:
        _flowers(o)
    if slash == 1:
        for ln in ([(52, 9), (62, 24)], [(56, 8), (66, 23)], [(60, 7), (70, 22)]):
            o.line(ln, "#E53935", 2)
    if slash == 0:
        for ln in ([(55, 17), (59, 13)], [(56.5, 19.5), (61, 16.5)], [(57, 22), (62, 20.5)]):
            o.line(ln, "#F4F4F4", 1.2)
    if anger:
        for ln in ([(55, -5), (55, 1)], [(59, -5), (59, 1)], [(52.5, -3), (61.5, -3)], [(52.5, -0.5), (61.5, -0.5)]):
            o.line(ln, "#E53935", 1.6)
    for x, y, s_, c, z in fx:
        o.text(x, y, s_, c, z)
    return o


def art_sleep(b, breath=0.0, tailx=0.0, zs=()):
    o = Ops()
    base, belly, kind = b["body"], b["belly"], b["kind"]
    pawc = b["point"] if kind == "siamese" else belly
    o.tube([(53, 52.5), (58, 50.5), (60 + tailx, 44), (57 + tailx * 1.6, 39)], 4.8, _tail_colors(b))
    dome = [(8, 53), (11, 44 - breath * .4), (24, 40 - breath), (40, 40 - breath), (53, 44 - breath * .4), (56, 53)]
    o.fan((32, 47), dome, base, [.16, .18, .04, -.10, -.18, -.24])
    if kind == "tabby":
        for p in ([(20, 41 - breath), (24, 40 - breath), (25, 47), (21, 47.4)],
                  [(38, 40 - breath), (42, 41 - breath), (41, 47.4), (37, 47)]):
            o.facet(p, b["mark"])
    elif kind == "calico":
        o.facet([(8, 53), (11, 44), (24, 40), (22, 53)], lit(b["o"], 0.02))
        o.facet([(40, 40), (53, 44), (56, 53), (44, 53)], lit(b["k"], -0.04))
    hd = head_ops(b, "sleep", "none", False)
    o.add(xf(hd, ang=4, dx=-1, dy=15 + breath * 0.7, pivot=(32.0, 34.0)))
    for x0 in (17, 39):
        o.facet([(x0, 50.5), (x0 + 8, 50.5), (x0 + 8.5, 54), (x0 - .5, 54)], pawc)
    for x, y, s_, c, z in zs:
        o.text(x, y, s_, c, z)
    return o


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
            cv.create_polygon(flat, fill=it[2], outline=it[3], width=1)
        elif k == "l":
            flat = [c for p in it[1] for c in P(*p)]
            cv.create_line(flat, fill=it[2], width=max(1, round(it[3] * S)), capstyle="round", joinstyle="round")
        else:
            x, y = P(*it[1])
            cv.create_text(x, y, text=it[2], fill=it[3], font=(ACTIVE_FONT, -max(7, round(it[4] * S)), "bold"))


class Note:
    def __init__(self, app, d, editing=False):
        k = app.k
        self.app, self.d, self.k = app, d, k
        self.WIN = int(280 * k)
        self.EW, self.EH = int(184 * k), int(152 * k)
        self.mode = "stuck"
        self.busy = False
        self.font = tkfont.Font(family=ACTIVE_FONT, size=-round(13 * k))
        self.lines = []

        w = tk.Toplevel(app.root)
        self.win = w
        w.overrideredirect(True)
        w.attributes("-topmost", True)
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

    def colors(self):
        return PASTELS[self.d.get("color", 0) % len(PASTELS)]

    def _build_editor(self):
        k = self.k
        front, edge = self.colors()
        self.ef = tk.Frame(self.win, bg=front, highlightbackground=edge, highlightthickness=2)
        self.head = tk.Frame(self.ef, bg=edge, height=int(24 * k))
        self.head.pack(fill="x")
        self.head.pack_propagate(False)
        title = tk.Label(self.head, text="메모", bg=edge, fg="#4A4A4A", font=(ACTIVE_FONT, -round(11 * k), "bold"))
        title.pack(side="left", padx=8)

        close_btn = tk.Label(
            self.head, text="✕", bg=edge, fg="#4A4A4A", cursor="hand2",
            font=(ACTIVE_FONT, -round(11 * k), "bold"), padx=int(6 * k)
        )
        close_btn.pack(side="right", padx=(0, 2), pady=2)
        close_btn.bind("<Button-1>", lambda e: self._close_editor())

        btn = tk.Label(self.head, text="붙이기", bg="#EF6C6C", fg="#FFFFFF", cursor="hand2",
                       font=(ACTIVE_FONT, -round(11 * k), "bold"), padx=int(8 * k))
        btn.pack(side="right", padx=4, pady=2)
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

    def wrap(self, text):
        k = self.k
        maxw = (144 - 24) * k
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
        maxl = max(1, int((122 - 34) * k / ls))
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

    def _bent_sheet_pts(self, hw, hh, bend):
        top_arch = bend * 9.0
        bot_arch = bend * 7.0
        side_pinch = abs(bend) * 4.5
        cut = 20
        top = [(-hw * (1 - 0.04 * abs(bend)), -hh + top_arch * 0.35),
               (0.0, -hh - top_arch),
               (hw * (1 - 0.04 * abs(bend)), -hh + top_arch * 0.35)]
        right = [(hw - side_pinch * 0.5, 0.0),
                 (hw - side_pinch, hh - cut + bend * 3.0)]
        corner_flap = [(hw - cut * 0.65 + bend * 5.0, hh - cut * 0.45 - abs(bend) * 4.0)]
        bot = [(hw - cut, hh + bot_arch * 0.4),
               (0.0, hh + bot_arch),
               (-hw, hh + bot_arch * 0.25)]
        left = [(-hw + side_pinch * 0.5, 0.0)]
        return top + right + corner_flap + bot + left

    def draw(self, theta, pin_dy=0.0, pin_dx=0.0, pin_r=1.0, show_pin=True, bend=0.0):
        cv, k = self.cv, self.k
        cv.delete("all")
        front, edge = self.colors()
        back = mix(front, "#FFFFFF", 0.58)
        th = math.radians(theta)
        c, s = math.cos(th), math.sin(th)
        m = self.WIN / 2

        def R(dx, dy, ox=0.0, oy=0.0):
            dx, dy = dx * k, dy * k
            return (m + dx * c + dy * s + ox, m - dx * s + dy * c + oy)

        def flat(pts, ox=0.0, oy=0.0):
            return [v for p in pts for v in R(p[0], p[1], ox, oy)]

        hw, hh, cut = 72, 60, 20
        if abs(bend) > 0.02:
            outline = self._bent_sheet_pts(hw, hh, bend)
            shade_fill = mix(front, "#000000", min(0.18, abs(bend) * 0.14))
            cv.create_polygon(flat(outline, 3.0 * k, 5.0 * k), fill="#000000", outline="", stipple="gray25", tags="sh")
            cv.create_polygon(flat(outline), fill=shade_fill, outline=edge, tags="paper")
            curl_p1 = (hw * 0.35, -hh * 0.35 + bend * 10)
            curl_p2 = (hw + bend * 12, -hh * 0.15 - bend * 8)
            curl_p3 = (hw * 0.65 + bend * 8, hh * 0.45 - bend * 6)
            curl_p4 = (hw * 0.2, hh * 0.25)
            cv.create_polygon(flat([curl_p1, curl_p2, curl_p3, curl_p4]), fill=back, outline=edge, tags="paper")
            if self.lines:
                x, y = R(-hw + 12, -hh + 22)
                try:
                    cv.create_text(x, y, text="\n".join(self.lines), anchor="nw", font=self.font,
                                   fill="#3A3A3A", angle=theta, tags="paper")
                except tk.TclError:
                    cv.create_text(x, y, text="\n".join(self.lines), anchor="nw", font=self.font,
                                   fill="#3A3A3A", tags="paper")
        else:
            outline = [(-hw, -hh), (hw, -hh), (hw, hh - cut), (hw - cut, hh), (-hw, hh)]
            cv.create_polygon(flat(outline, 3.5 * k, 5 * k), fill="#000000", outline="", stipple="gray25", tags="sh")
            cv.create_polygon(flat(outline), fill=front, outline=edge, tags="paper")
            cv.create_polygon(flat([(-hw, -hh), (hw, -hh), (hw, -hh + 14), (-hw, -hh + 14)]),
                              fill=mix(front, "#000000", 0.05), outline="", tags="paper")
            if self.lines:
                x, y = R(-hw + 12, -hh + 24)
                kw = dict(text="\n".join(self.lines), anchor="nw", font=self.font, fill="#3A3A3A", tags="paper")
                try:
                    cv.create_text(x, y, angle=theta, **kw)
                except tk.TclError:
                    cv.create_text(x, y, **kw)
            A, B, D = (hw, hh - cut), (hw - cut, hh), (hw - cut, hh - cut)
            cv.create_polygon(flat([A, B, D], 1.5 * k, 2.5 * k), fill="#000000", outline="", stipple="gray25", tags="sh")
            cv.create_polygon(flat([A, B, D]), fill=back, outline=edge, tags="paper")
            cv.create_line(flat([(hw - cut + 4, hh - cut + 10), (hw - cut + 10, hh - cut + 4)]),
                           fill=mix(back, "#000000", 0.08), width=max(1, round(k)), tags="paper")

        if show_pin:
            px, py = R(0, -hh + 12, pin_dx * k, pin_dy * k)
            r = 6.5 * k * pin_r
            if pin_dy == 0:
                cv.create_oval(px - r + 2 * k, py - r + 3 * k, px + r + 2 * k, py + r + 3 * k,
                               fill="#000000", outline="", stipple="gray50", tags="sh")
            cv.create_oval(px - r, py - r, px + r, py + r, fill="#C62828", outline="#8E1B1B", tags="pin")
            r2 = r * 0.72
            cv.create_oval(px - r2, py - r2, px + r2, py + r2, fill="#EF5350", outline="", tags="pin")
            r3 = r * 0.3
            cv.create_oval(px - r * 0.45 - r3, py - r * 0.45 - r3, px - r * 0.45 + r3, py - r * 0.45 + r3,
                           fill="#FFCDD2", outline="", tags="pin")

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
        if self.dragging:
            self.dragging = False
            self.last_drag_x = None
            l, t, r, bm = work_area()
            self.x = max(float(l), min(float(r - self.Wp), self.x))
            self.home_x = int(self.x)
            self.y = float(bm - self.Hp + 2 * self.S)
            self.dangle_ang = 0.0
            self.dangle_vel = 0.0
            self.set_state("idle", 75)
        elif not self._moved:
            self.on_click()

    def pull_pin(self):
        if self.busy or self.mode != "stuck":
            return
        self.busy = True
        self.mode = "fall"
        if self in self.app.notes:
            self.app.notes.remove(self)
        self.app.save_notes()
        self.app.sync_add_button()
        self._pin_anim(0)

    def _pin_anim(self, i):
        n = 8
        if i < n:
            self.draw(self.d["tilt"] + i * 0.7, pin_dy=-5 * i - 0.8 * i * i, pin_dx=i * 1.3,
                      pin_r=1 + i * 0.08, bend=0.12 * i)
            self.win.after(28, lambda: self._pin_anim(i + 1))
        else:
            self.fx0 = float(self.d["cx"])
            self.fy = float(self.d["cy"])
            self.vy = 1.2 * self.k
            self.gravity = 0.55 * self.k
            self.max_vy = 18.0 * self.k
            self.ph = 0.0
            self.ft = 0
            self.sw = random.choice([-1, 1])
            self._fall()

    def _fall(self):
        k = self.k
        self.ft += 1
        self.ph += 0.16
        self.vy = min(self.vy + self.gravity, self.max_vy)
        self.fy += self.vy
        ramp = min(1.0, self.ft / 14)
        fx = self.fx0 + self.sw * 52 * k * ramp * math.sin(self.ph)
        theta = self.d["tilt"] * (1 - ramp * 0.6) + self.sw * 24 * ramp * math.cos(self.ph)
        bend = self.sw * (0.45 + 0.55 * math.sin(self.ph * 1.4))
        self.win.geometry("+%d+%d" % (int(fx - self.WIN / 2), int(self.fy - self.WIN / 2)))
        self.draw(theta, show_pin=False, bend=bend)
        if self.fy - 90 * k > SCREEN[1]:
            self.win.destroy()
            return
        self.win.after(30, self._fall)

    def snapshot(self):
        if self.mode == "edit":
            self.d["text"] = self.text.get("1.0", "end-1c")
            self.d["cx"] = int(self.win.winfo_x() + self.EW / 2)
            self.d["cy"] = int(self.win.winfo_y() + self.EH / 2)
        return self.d


class Pet:
    def __init__(self, app):
        self.app = app
        self.root = app.root
        k = app.k
        self.S = SCALE * k
        self.W_l, self.PAD = 86, 16
        self.H_l = 56 + self.PAD
        self.Wp, self.Hp = int(self.W_l * self.S), int(self.H_l * self.S)
        self.sprites = SpriteBank(self.Wp, self.Hp)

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
        self.y = float(bm - self.Hp + 2 * self.S)
        self.dir = random.choice([-1, 1])
        self.bubble = None
        self.bubble_job = None
        self.last_geo = None
        self.last_react = None
        self.was_sleep = False
        self.dragging = False
        self.dangle_ang = 0.0
        self.dangle_vel = 0.0
        self.last_drag_x = None
        self.picker_win = None
        self.next_fish = time.time() + random.randint(FISH_MINUTES[0] * 60, FISH_MINUTES[1] * 60)

        self.cv.bind("<ButtonPress-1>", self._press)
        self.cv.bind("<B1-Motion>", self._drag_motion)
        self.cv.bind("<ButtonRelease-1>", self._release)
        self.cv.bind("<Button-3>", lambda e: self.open_breed_picker())
        self.cv.bind("<Double-Button-1>", self._on_double_click)
        self.action_menu = None

        self.set_state("idle", 90)
        self.tick()

    def _close_action_menu(self):
        if self.action_menu is not None:
            try:
                self.action_menu.destroy()
            except Exception:
                pass
            self.action_menu = None

    def _on_double_click(self, event=None):
        self._close_action_menu()
        menu = tk.Toplevel(self.root)
        self.action_menu = menu
        menu.overrideredirect(True)
        menu.attributes("-topmost", True)
        menu.configure(bg="#FFFDF9", highlightthickness=1, highlightbackground="#E3D8C8")

        # 생선 먹기 버튼
        tk.Button(
            menu,
            text="생선 먹기",
            bg="#FFFDF9",
            fg="#2E2A27",
            relief="flat",
            bd=0,
            padx=10,
            pady=5,
            font=(ACTIVE_FONT, -round(11 * self.app.k)),
            command=lambda: (self._close_action_menu(), self.eat_fish()),
        ).pack(fill="x")

        # +메모 버튼
        tk.Button(
            menu,
            text="+메모",
            bg="#FFFDF9",
            fg="#2E2A27",
            relief="flat",
            bd=0,
            padx=10,
            pady=5,
            font=(ACTIVE_FONT, -round(11 * self.app.k)),
            command=lambda: (self._close_action_menu(), self.open_memo()),
        ).pack(fill="x")

        menu.update_idletasks()
        mw, mh = menu.winfo_reqwidth(), menu.winfo_reqheight()
        px = self.win.winfo_x() + int(self.Wp / 2 - mw / 2)
        py = self.win.winfo_y() - mh - 6
        menu.geometry(f"+{px}+{py}")

    def open_breed_picker(self):
        if self.picker_win is not None and self.picker_win.winfo_exists():
            self.picker_win.lift()
            return

        picker = tk.Toplevel(self.root)
        self.picker_win = picker
        picker.title("고양이 바꾸기")
        picker.attributes("-topmost", True)
        picker.resizable(False, False)
        picker.configure(bg="#FFFDF9", padx=12, pady=12)

        tk.Label(
            picker,
            text="원하는 고양이를 눌러보세요",
            bg="#FFFDF9",
            fg="#2E2E34",
            font=(ACTIVE_FONT, -13, "bold"),
        ).pack(pady=(0, 8))

        for item in BREEDS:
            is_cur = item["name"] == self.b["name"]
            label = f"{item['name']} (현재)" if is_cur else item["name"]
            btn = tk.Button(
                picker,
                text=label,
                bg="#FFF2A6" if is_cur else "#F3F4F6",
                fg="#2E2E34",
                relief="flat",
                padx=14,
                pady=6,
                cursor="hand2",
                font=(ACTIVE_FONT, -12, "bold" if is_cur else "normal"),
                command=lambda br=item, win=picker: (self._apply_breed(br), win.destroy()),
            )
            btn.pack(fill="x", pady=2)

        tk.Button(
            picker,
            text="+ 새 포스트잇",
            bg="#E6DAFF",
            fg="#2E2E34",
            relief="flat",
            padx=14,
            pady=5,
            cursor="hand2",
            font=(ACTIVE_FONT, -11, "bold"),
            command=lambda win=picker: (win.destroy(), self.app.new_note()),
        ).pack(fill="x", pady=(8, 2))

        tk.Button(
            picker,
            text="생선 주기",
            bg="#D2E9FF",
            fg="#2E2E34",
            relief="flat",
            padx=14,
            pady=5,
            cursor="hand2",
            font=(ACTIVE_FONT, -11, "bold"),
            command=lambda win=picker: (win.destroy(), self.start_fish()),
        ).pack(fill="x", pady=2)

        tk.Button(
            picker,
            text="종료",
            bg="#FFD3E0",
            fg="#2E2E34",
            relief="flat",
            padx=14,
            pady=5,
            cursor="hand2",
            font=(ACTIVE_FONT, -11, "bold"),
            command=lambda win=picker: (win.destroy(), self.app.quit()),
        ).pack(fill="x", pady=(6, 0))

    def _apply_breed(self, breed):
        self.b = breed
        self.app.settings["last_breed"] = breed["name"]
        self.app.save_settings()
        self.render()
        self.say(f"{breed['name']}로 변신했다옹!", 2500)

    def set_state(self, st, dur=None):
        self.state, self.t, self.dur = st, 0, dur

    def sleep_now(self):
        if self.state in ("walk_out", "away", "walk_in", "eat", "drag"):
            return
        self.close_bubble()
        self.set_state("sleep", random.randint(500, 1100))

    def start_fish(self):
        if self.dragging:
            return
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
            if r < 0.25:
                self.set_state("walk", rnd(120, 240))
            elif r < 0.65:
                self.set_state("sleep", rnd(500, 1100))
            elif r < 0.90:
                self.set_state("groom", rnd(90, 140))
            else:
                self.set_state("idle", rnd(50, 100))
    def _scruff_screen_pos(self):
        scx = self.x + (32 + 10) * self.S
        scy = self.y + (32 + self.PAD) * self.S
        return scx, scy

    def _press(self, e):
        if self.state in ("walk_out", "away", "walk_in", "eat"):
            return
        self._p_root = (e.x_root, e.y_root)
        scx, scy = self._scruff_screen_pos()
        self._grab_ox = e.x_root - scx
        self._grab_oy = e.y_root - scy
        self._moved = False
        self.last_drag_x = e.x_root

    def _drag_motion(self, e):
        if self.state in ("walk_out", "away", "walk_in", "eat"):
            return
        if not self._moved and math.hypot(e.x_root - self._p_root[0], e.y_root - self._p_root[1]) > 5:
            self._moved = True
            self.dragging = True
            self.was_sleep = self.state == "sleep"
            self.set_state("drag", None)
            
        if self.dragging:
            dx_move = 0.0 if self.last_drag_x is None else (e.x_root - self.last_drag_x)
            self.last_drag_x = e.x_root
            self.dangle_vel += max(-8.0, min(8.0, -dx_move * 0.45))
            target_scx = e.x_root - self._grab_ox
            target_scy = e.y_root - self._grab_oy
            self.x = target_scx - (32 + 10) * self.S
            self.y = target_scy - (32 + self.PAD) * self.S

    def on_click(self):
        if self.state in ("walk_out", "away", "walk_in", "eat", "drag"):
            return
        self.was_sleep = self.state == "sleep"
        choice = random.choice(["aegyo", "annoyed", "scratch"])
        self.set_state(choice, 20)

    def _release(self, e):
        if self.dragging:
            self.dragging = False
            self.last_drag_x = None
            l, t, r, bm = work_area()
            self.x = max(float(l), min(float(r - self.Wp), self.x))
            self.home_x = int(self.x)
            self.y = float(bm - self.Hp + 2 * self.S)
            self.dangle_ang = 0.0
            self.dangle_vel = 0.0
            self.set_state("idle", 75)
        elif not self._moved:
            self.on_click()  

        if self.dragging:
            self.dragging = False
            self.last_drag_x = None
            l, t, r, bm = work_area()
            self.x = max(float(l), min(float(r - self.Wp), self.x))
            self.home_x = int(self.x)
            self.y = float(bm - self.Hp + 2 * self.S)
            self.dangle_ang = 0.0
            self.dangle_vel = 0.0
            self.set_state("idle", 75)
        elif not self._moved:
            self.on_click()


    def greet(self):
        todos = read_lines(TODO_FILE)
        msg = " ㅎㅇ 왜 옴 게임하려고? 공부 좀 해라 ㅉㅉ"
        if todos:
            msg += "\n\n오늘 할 일\n" + "\n".join("☐ " + t for t in todos[:3])
        self.say(msg, 8000)

    def say(self, text, ms=6000):
        self.close_bubble()
        return

        pad_x, pad_y = int(13 * k), int(9 * k)
        radius = int(14 * k)
        tail_h = int(8 * k)
        max_w = int(225 * k)

        probe = tk.Label(b, text=text, font=(ACTIVE_FONT, -round(13 * k)), wraplength=max_w, justify="left")
        probe.update_idletasks()
        tw = max(int(36 * k), probe.winfo_reqwidth())
        th = max(int(18 * k), probe.winfo_reqheight())
        probe.destroy()

        bw = tw + pad_x * 2 + 4
        bh = th + pad_y * 2 + tail_h + 4
        cv = tk.Canvas(b, width=bw, height=bh, bg=TRANS, highlightthickness=0)
        cv.pack()

        bg_fill = "#FFFDF9"
        border_color = "#E3D8C8"
        text_color = "#2E2A27"
        border_w = max(1, round(1.5 * k))

        box_h = bh - tail_h - 2
        box_pts = round_rect_pts(2, 2, bw - 2, box_h, radius)
        flat_box = [v for p in box_pts for v in p]
        cv.create_polygon(
            flat_box,
            fill=bg_fill,
            outline=border_color,
            width=border_w,
            smooth=False,
        )

        tx = max(radius + 8 * k, min(bw - radius - 8 * k, bw / 2))
        by = box_h
        cv.create_polygon(
            [tx - 6 * k, by, tx + 6 * k, by, tx, bh - 2],
            fill=bg_fill,
            outline=border_color,
            width=border_w,
        )
        cv.create_line(
            tx - 5 * k + 1,
            by,
            tx + 5 * k - 1,
            by,
            fill=bg_fill,
            width=max(1, round(2 * k)),
        )

        text_cx = (2 + (bw - 2)) / 2
        text_cy = (2 + box_h) / 2
        cv.create_text(
            text_cx,
            text_cy,
            text=text,
            fill=text_color,
            font=(ACTIVE_FONT, -round(12 * k)),
            justify="center",
            anchor="center",
            width=max_w,
        )

        b.update_idletasks()
        w, h = b.winfo_reqwidth(), b.winfo_reqheight()
        l, t, r, bm = work_area()
        cx = self.win.winfo_x() + self.Wp / 2
        x = int(min(max(cx - w / 2, l), r - w))
        y = int(self.win.winfo_y() + 6 * self.S - h)
        if y < t:
            y = t
        b.geometry("+%d+%d" % (x, y))
        cv.bind("<Button-1>", lambda e: self.close_bubble())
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

    def tick(self):
        l, t, r, b = work_area()
        self.t += 1
        st = self.state
        sp = 5 * self.app.k

        if st == "drag":
            acc = -0.09 * self.dangle_ang + 0.35 * math.sin(self.t * 0.28)
            self.dangle_vel = (self.dangle_vel + acc) * 0.90
            self.dangle_ang = max(-26.0, min(26.0, self.dangle_ang + self.dangle_vel))
        elif st == "walk_out":
            self.x += self.dir * sp
            self.y = float(b - self.Hp + 2 * self.S)
            if self.x < l - self.Wp - 5 or self.x > r + 5:
                self.set_state("away", 35)
        elif st == "away":
            if self.t >= self.dur:
                self.dir = -self.dir
                self.x = float(l - self.Wp if self.dir > 0 else r)
                self.y = float(b - self.Hp + 2 * self.S)
                self.set_state("walk_in")
        elif st == "walk_in":
            self.x += self.dir * sp
            self.y = float(b - self.Hp + 2 * self.S)
           
        else:
            self.y = float(b - self.Hp + 2 * self.S)
            if self.dur is not None and self.t >= self.dur:
                self.next_state()

        if self.state != "away":
            self.render()
        self.place()
        self.root.after(FRAME_MS, self.tick)

    def place(self):
        geo = "%dx%d+%d+%d" % (self.Wp, self.Hp, int(self.x), int(self.y))
        if geo != self.last_geo:
            self.win.geometry(geo)
            self.last_geo = geo
        if self.t % 80 == 0:
            self.win.attributes("-topmost", True)
            self.win.lift()

    def _current_pose_key(self):
        st, t = self.state, self.t
        if st == "sleep":
            return "sleep"
        if st == "drag":
            return "drag"
        if st == "eat":
            return "eat"
        if st in ("walk_out", "walk_in"):
            return "walk"
        if st == "groom":
            return "groom"
        if st == "aegyo":
            return "aegyo"
        if st == "annoyed":
            return "annoyed"
        if st == "scratch":
            return "scratch"
        return "stand_closed" if (t % 110) < 3 else "stand_open"

    def render(self):
        st, t, b = self.state, self.t, self.b
        pose_key = self._current_pose_key()
        sprite = self.sprites.get(b["code"], pose_key)

        if sprite is not None:
            self.cv.delete("all")
            self.cv.create_image(self.Wp // 2, self.Hp // 2, image=sprite)
            return

        flip = self.dir < 0 and st != "drag"
        ox = 10
        if st == "sleep":
            fx = []
            for i in range(3):
                p = ((t * 0.45 + i * 13) % 39) / 39
                fx.append((52 + p * 12, 25 - p * 20, "z" if i % 2 else "Z", "#7F8FD0", 5 + p * 5))
            o = art_sleep(b, math.sin(t * 0.09), math.sin(t * 0.05), fx)
        elif st == "drag":
            sw = math.sin(t * 0.25)
            lift = 3.0 + 1.5 * abs(sw)
            o = art_cat(b, face="happy" if abs(self.dangle_ang) < 8 else "open",
                        mouth="none", blush=True, tilt=self.dangle_ang * 0.35,
                        swing=sw * 1.4, liftl=lift, liftr=lift)
            o = xf(o, ang=self.dangle_ang, pivot=(32.0, 32.0))
        elif st == "eat":
            frac = max(0.0, 1.0 - t / (self.dur * 0.9))
            bob = -1.2 if (t // 6) % 2 else 0.0
            o = art_cat(b, face="happy", mouth="open" if (t // 6) % 2 == 0 else "none",
                        hdy=bob, swing=math.sin(t * 0.25), fish=frac)
        elif st in ("walk_out", "walk_in"):
            step = math.sin(t * 0.45)
            o = art_cat(b, face="open", swing=math.sin(t * 0.35),
                        liftl=max(0.0, step * 2.5), liftr=max(0.0, -step * 2.5),
                        fish=1.0 if st == "walk_in" else None)
        else:
            kw = {}
            if st == "idle":
                kw = dict(face="blink" if (t % 110) < 3 else "open", swing=math.sin(t * 0.07))
            elif st == "groom":
                kw = dict(face="happy", lpaw=(36.0, 26.0 + (-2.0 if (t // 5) % 2 else 1.0)),
                          swing=math.sin(t * 0.07))
            elif st == "aegyo":
                fx = []
                for i in range(3):
                    p = ((t * 0.6 + i * 14) % 42) / 42
                    fx.append((38 + i * 7 + 3 * math.sin(p * 6), 7 - p * 14, "♥", "#FF6B8B", 6 + 3 * (1 - p)))
                kw = dict(face="happy", blush=True, hdy=-1.3 * abs(math.sin(t * 0.35)),
                          swing=math.sin(t * 0.5), flowers=True, fx=fx)
            elif st == "annoyed":
                kw = dict(face="angry", mouth="open" if (t // 5) % 2 == 0 else "none",
                          hdx=1.0 if (t // 2) % 2 else -1.0, swing=math.sin(t * 0.9), anger=True)
            elif st == "scratch":
                f = (t // 4) % 2
                kw = dict(face="angry", mouth="open",
                          rpaw=(54.0, 22.0) if f == 0 else (55.0, 33.0),
                          slash=f, swing=math.sin(t * 0.6))
            o = art_cat(b, **kw)
        paint(self.cv, o, self.S, self.Wp, flip, ox, self.PAD)


class App:
    def __init__(self):
        enable_dpi_awareness()
        ensure_files()
        self.root = tk.Tk()
        self.root.withdraw()
        self.root.report_callback_exception = lambda *a: log_error(a)
        pick_font(self.root)
        SCREEN[0], SCREEN[1] = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        self.k = max(1.0, min(3.0, self.root.winfo_fpixels("1i") / 96.0))
        self.settings = load_json(SETTINGS_FILE, {})
        self.notes = []
        self.add_btn = None
        self.load_notes()
        self.pet = Pet(self)
        self.sync_add_button()
        self.root.after(2000, self.pet.greet)

    def sync_add_button(self):
        if getattr(self, "add_btn", None):
            try:
                self.add_btn.withdraw()
            except Exception:
                pass

    def position_add_button(self):
        if not self.add_btn or not self.add_btn.winfo_ismapped():
            return
        bw, bh = self.add_btn_size
        l, t, r, bm = work_area()
        px = int(min(max(self.pet.x + self.pet.Wp + 6 * self.k, l + 4), r - bw - 4))
        py = int(bm - bh - 4 * self.k)
        self.add_btn.geometry("%dx%d+%d+%d" % (bw, bh, px, py))

    def load_notes(self):
        data = load_json(NOTES_FILE, None)
        first = data is None
        if first:
            data = [{"cx": 160, "cy": 150, "color": 0, "tilt": 3.5,
                     "text": "포스트잇이다옹!\n· 클릭하면 수정\n· 빨간 핀을 뽑으면\n  종이가 떨어진다옹"}]
            self.settings["note_counter"] = 1
            self.save_settings()
        for d in data:
            if "cx" not in d:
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
        d = {"cx": int(sw * 0.5 + random.randint(-200, 200)), "cy": int(sh_ * 0.36 + random.randint(-80, 80)),
             "text": "", "color": n % len(PASTELS),
             "tilt": random.choice([-1, 1]) * random.uniform(2.5, 5.0)}
        note = Note(self, d, editing=True)
        self.notes.append(note)
        self.save_notes()
        self.sync_add_button()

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