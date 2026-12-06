#!/usr/bin/env python3
"""Draw Homeshelf's own artwork with Pillow: book avatars, and app icon ideas.
   python3 tools/make_avatars.py avatars   -> src/images/avatars/avatar_01..12.png
   python3 tools/make_avatars.py icons     -> docs/icon-ideas/icon_a..f.png
   python3 tools/make_avatars.py appicon   -> src/images/icon_focus_*.png and splash_*.png (design A)
Pillow is only needed to redraw the art; the Roku app just ships the PNGs."""
import math, sys
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
GOLD, CREAM, BLUE, ROSE, INK = (255, 213, 79), (244, 238, 222), (74, 138, 200), (214, 110, 100), (16, 16, 20)
SS = 4  # draw four times larger, then shrink for smooth edges


def canvas(w, h, top, bottom=None):
    img = Image.new("RGB", (w * SS, h * SS), top)
    if bottom:
        d = ImageDraw.Draw(img)
        for y in range(h * SS):
            t = y / (h * SS - 1)
            d.line([(0, y), (w * SS, y)], fill=tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
    return img


def glow(img, color, corner=(1.0, 0.0), strength=0.6, reach=0.9):
    """Soft colour from one corner, like the app's glow."""
    w, h = img.size
    px = img.load()
    cx, cy = corner[0] * w, corner[1] * h
    for y in range(0, h):
        for x in range(0, w):
            d = math.hypot((x - cx) / w, (y - cy) / h) / reach
            a = max(0.0, 1 - d) ** 2 * strength
            if a > 0:
                r, g, b = px[x, y]
                px[x, y] = (int(r + (color[0] - r) * a), int(g + (color[1] - g) * a), int(b + (color[2] - b) * a))


def finish(img, w, h, path):
    img.resize((w, h), Image.LANCZOS).save(path)


class Pen:
    """Draw in normal (1x) coordinates on a supersampled canvas."""
    def __init__(self, img):
        self.d, self.img = ImageDraw.Draw(img), img

    def s(self, v):
        return [(x * SS, y * SS) for x, y in v]

    def rect(self, x, y, w, h, fill, r=0):
        if r: self.d.rounded_rectangle([x * SS, y * SS, (x + w) * SS, (y + h) * SS], r * SS, fill=fill)
        else: self.d.rectangle([x * SS, y * SS, (x + w) * SS, (y + h) * SS], fill=fill)

    def circle(self, cx, cy, r, fill=None, outline=None, width=0):
        self.d.ellipse([(cx - r) * SS, (cy - r) * SS, (cx + r) * SS, (cy + r) * SS], fill=fill, outline=outline, width=int(width * SS))

    def poly(self, pts, fill):
        self.d.polygon(self.s(pts), fill=fill)

    def arc(self, cx, cy, r, start, end, color, width):
        self.d.arc([(cx - r) * SS, (cy - r) * SS, (cx + r) * SS, (cy + r) * SS], start, end, fill=color, width=int(width * SS))

    def line(self, pts, color, width):
        self.d.line(self.s(pts), fill=color, width=int(width * SS), joint="curve")


# ---------------------------------------------------------------- avatars (drawn on a 256 square)
def book_stack(p):
    for i, (c, w) in enumerate([(GOLD, 150), (CREAM, 130), (BLUE, 140)]):
        p.rect(128 - w / 2 + (8 if i == 1 else -4 * i), 70 + i * 48, w, 42, c, 8)
        p.rect(128 - w / 2 + (8 if i == 1 else -4 * i) + 14, 70 + i * 48 + 16, w - 28, 8, INK + (0,) if False else (0, 0, 0), 4) if False else None


def open_book(p):
    p.poly([(128, 190), (40, 168), (40, 74), (128, 96)], CREAM)
    p.poly([(128, 190), (216, 168), (216, 74), (128, 96)], (226, 218, 196))
    p.line([(128, 96), (128, 190)], GOLD, 6)
    for i in range(3):
        p.line([(58, 100 + i * 20), (112, 112 + i * 20)], (190, 180, 160), 5)
        p.line([(144, 112 + i * 20), (198, 100 + i * 20)], (180, 170, 150), 5)


def owl(p):
    p.circle(128, 142, 70, CREAM)
    p.poly([(70, 98), (84, 50), (112, 84)], CREAM)
    p.poly([(186, 98), (172, 50), (144, 84)], CREAM)
    for x in (100, 156):
        p.circle(x, 128, 26, GOLD)
        p.circle(x, 128, 12, INK)
    p.poly([(116, 152), (140, 152), (128, 176)], (230, 130, 50))


def glasses(p):
    p.circle(88, 128, 44, outline=GOLD, width=10)
    p.circle(168, 128, 44, outline=GOLD, width=10)
    p.arc(128, 124, 14, 200, 340, GOLD, 10)
    p.line([(44, 120), (22, 104)], GOLD, 10)
    p.line([(212, 120), (234, 104)], GOLD, 10)
    p.rect(60, 186, 136, 14, CREAM, 6)


def quill(p):
    p.poly([(190, 36), (214, 60), (130, 170), (100, 176), (96, 150)], CREAM)
    p.line([(200, 48), (104, 164)], GOLD, 5)
    p.poly([(98, 168), (84, 214), (110, 190)], GOLD)
    p.rect(60, 206, 140, 14, CREAM, 6)


def bookmark(p):
    p.rect(78, 40, 100, 176, GOLD, 8)
    p.poly([(78, 214), (128, 168), (178, 214)], (0, 0, 0)) if False else None
    p.poly([(78, 190), (128, 150), (178, 190), (178, 216), (78, 216)], (40, 40, 60)) if False else None
    p.poly([(88, 216), (128, 176), (168, 216)], p.bg_at(200))
    p.line([(104, 70), (152, 70)], INK, 8)
    p.line([(104, 96), (152, 96)], INK, 8)


def lamp(p):
    p.poly([(84, 60), (172, 60), (204, 128), (52, 128)], GOLD)
    p.rect(122, 128, 12, 70, CREAM)
    p.rect(88, 196, 80, 14, CREAM, 6)
    p.poly([(52, 128), (204, 128), (232, 236), (24, 236)], (255, 240, 180)) if False else None


def headphones(p):
    p.arc(128, 132, 74, 180, 360, GOLD, 18)
    p.rect(44, 124, 38, 76, CREAM, 14)
    p.rect(174, 124, 38, 76, CREAM, 14)
    p.rect(98, 150, 60, 54, (230, 224, 204), 8)
    p.line([(128, 150), (128, 204)], GOLD, 5)


def moon_book(p):
    p.circle(128, 96, 56, CREAM)
    p.circle(150, 82, 52, (0, 0, 0)) if False else None
    p.circle(152, 84, 48, p.bg_at(84))
    p.poly([(128, 214), (50, 196), (50, 150), (128, 166)], CREAM)
    p.poly([(128, 214), (206, 196), (206, 150), (128, 166)], (226, 218, 196))
    p.line([(128, 166), (128, 214)], GOLD, 5)


def cat(p):
    p.circle(128, 140, 70, CREAM)
    p.poly([(70, 110), (76, 48), (118, 84)], CREAM)
    p.poly([(186, 110), (180, 48), (138, 84)], CREAM)
    for x in (100, 156):
        p.circle(x, 134, 12, INK)
        p.circle(x + 3, 130, 4, CREAM)
    p.poly([(120, 156), (136, 156), (128, 166)], ROSE)
    for dy, dx in ((0, 0), (14, 6)):
        p.line([(60, 160 + dy), (100, 164 + dy - dx / 2)], (120, 110, 100), 4)
        p.line([(196, 160 + dy), (156, 164 + dy - dx / 2)], (120, 110, 100), 4)
    p.rect(70, 208, 116, 20, GOLD, 6)


def mug(p):
    p.rect(66, 100, 110, 100, CREAM, 18)
    p.circle(180, 146, 30, outline=CREAM, width=14)
    for x in (96, 126, 156):
        p.line([(x, 84), (x + 8, 66), (x, 48)], (210, 205, 190), 7)
    p.rect(54, 204, 150, 18, GOLD, 8)


def worm(p):
    for i, (x, y) in enumerate([(54, 190), (92, 172), (128, 160), (164, 150)]):
        p.circle(x, y, 32, GOLD if i % 2 else CREAM)
    p.circle(190, 118, 44, CREAM)
    p.circle(176, 114, 22, outline=INK, width=6)
    p.circle(206, 114, 22, outline=INK, width=6)
    p.circle(176, 114, 6, INK)
    p.circle(206, 114, 6, INK)
    p.arc(190, 130, 16, 20, 160, INK, 6)
    p.line([(184, 76), (176, 52)], CREAM, 6)
    p.line([(204, 76), (214, 54)], CREAM, 6)


AVATARS = [
    (book_stack, (43, 92, 143), (24, 52, 90)), (open_book, (120, 70, 150), (70, 40, 100)),
    (owl, (60, 110, 100), (30, 70, 70)), (glasses, (160, 80, 60), (110, 50, 40)),
    (quill, (50, 80, 130), (28, 50, 90)), (bookmark, (60, 120, 80), (30, 80, 55)),
    (lamp, (110, 60, 110), (60, 35, 75)), (headphones, (45, 100, 150), (25, 60, 100)),
    (moon_book, (40, 50, 100), (20, 25, 60)), (cat, (150, 110, 50), (100, 70, 30)),
    (mug, (140, 70, 90), (90, 40, 60)), (worm, (70, 130, 110), (35, 85, 75)),
]


def book_stack(p):  # replaces the earlier draft above
    spots = [(GOLD, 160, 58), (CREAM, 140, 92), (BLUE, 150, 126), (ROSE, 130, 160)]
    for i, (colour, w, y) in enumerate(spots):
        x = 128 - w / 2 + (10 if i % 2 else -6)
        p.rect(x, y, w, 30, colour, 8)
        p.rect(x + 14, y + 11, 30, 8, INK, 4)


AVATARS[0] = (book_stack, (43, 92, 143), (24, 52, 90))


# ---------------------------------------------------------------- genre avatars
RED = (232, 96, 108)
ORANGE = (240, 150, 60)


def rocket(p):  # science fiction
    p.poly([(128, 34), (96, 112), (160, 112)], CREAM)
    p.rect(96, 108, 64, 84, CREAM, 8)
    p.poly([(96, 146), (60, 204), (96, 188)], GOLD)
    p.poly([(160, 146), (196, 204), (160, 188)], GOLD)
    p.circle(128, 136, 15, BLUE)
    p.circle(128, 136, 15, outline=GOLD, width=5)
    p.poly([(110, 192), (146, 192), (128, 238)], ORANGE)
    for x, y in ((40, 60), (210, 90), (60, 150), (200, 170)):
        p.circle(x, y, 4, CREAM)


def planet(p):  # science fiction
    pts = [(128 + 100 * math.cos(t) * math.cos(-0.35) - 28 * math.sin(t) * math.sin(-0.35),
            132 + 100 * math.cos(t) * math.sin(-0.35) + 28 * math.sin(t) * math.cos(-0.35))
           for t in [i * math.pi / 30 for i in range(61)]]
    p.circle(128, 132, 54, GOLD)
    p.line(pts, CREAM, 9)
    for x, y in ((40, 56), (206, 52), (214, 196), (46, 206)):
        p.circle(x, y, 4, CREAM)


def heart(p):  # romance
    p.circle(94, 106, 40, RED)
    p.circle(162, 106, 40, RED)
    p.poly([(56, 124), (200, 124), (128, 214)], RED)
    p.circle(88, 94, 10, (255, 190, 195))


def ghost(p):  # horror
    p.circle(128, 112, 60, CREAM)
    p.rect(68, 112, 120, 84, CREAM)
    for x in (88, 128, 168):
        p.circle(x, 196, 20, CREAM)
    for x in (104, 152):
        p.circle(x, 116, 10, INK)
    p.circle(128, 148, 9, INK)


def bat(p):  # horror
    p.poly([(106, 122), (28, 84), (50, 128), (30, 166), (72, 150), (92, 178), (112, 152)], INK)
    p.poly([(150, 122), (228, 84), (206, 128), (226, 166), (184, 150), (164, 178), (144, 152)], INK)
    p.circle(128, 124, 30, INK)
    p.poly([(106, 106), (110, 66), (128, 98)], INK)
    p.poly([(150, 106), (146, 66), (128, 98)], INK)
    for x in (116, 140):
        p.circle(x, 120, 6, GOLD)


def scroll(p):  # history
    p.rect(62, 62, 132, 132, CREAM, 6)
    p.rect(46, 46, 164, 28, GOLD, 14)
    p.rect(46, 182, 164, 28, GOLD, 14)
    for i in range(4):
        p.line([(84, 92 + i * 24), (172, 92 + i * 24)], (186, 176, 154), 6)


def temple(p):  # history
    p.poly([(36, 100), (220, 100), (128, 44)], CREAM)
    p.rect(52, 106, 152, 12, CREAM)
    for x in (64, 100, 136, 172):
        p.rect(x, 122, 22, 70, CREAM, 4)
    p.rect(44, 194, 168, 22, GOLD, 4)


def castle(p):  # fantasy
    p.rect(66, 110, 124, 100, CREAM)
    p.rect(44, 78, 44, 132, (228, 220, 198))
    p.rect(168, 78, 44, 132, (228, 220, 198))
    for x in (44, 60, 76, 168, 184, 200):
        p.rect(x, 66, 12, 14, (228, 220, 198))
    for x in (84, 112, 140):
        p.rect(x, 98, 12, 14, CREAM)
    p.rect(110, 158, 36, 52, INK, 0)
    p.circle(128, 158, 18, INK)
    p.line([(128, 98), (128, 50)], GOLD, 5)
    p.poly([(128, 50), (166, 62), (128, 74)], GOLD)


def wizard(p):  # fantasy
    p.poly([(128, 28), (78, 178), (178, 178)], BLUE)
    p.rect(44, 170, 168, 30, GOLD, 15)
    p.rect(88, 140, 80, 14, GOLD)
    for x, y, r in ((124, 84, 8), (112, 118, 5), (146, 108, 5)):
        p.circle(x, y, r, CREAM)


def magnifier(p):  # mystery
    p.circle(108, 108, 56, outline=CREAM, width=14)
    p.line([(150, 150), (206, 206)], GOLD, 24)
    p.arc(108, 108, 36, 200, 260, (190, 215, 245), 8)


def bulb(p):  # self help
    p.circle(128, 108, 58, GOLD)
    p.poly([(98, 148), (158, 148), (150, 184), (106, 184)], GOLD)
    p.rect(104, 186, 48, 12, CREAM, 5)
    p.rect(112, 202, 32, 12, CREAM, 5)
    for a in (-60, -30, 0, 30, 60):
        r1, r2 = 74, 94
        x = math.sin(math.radians(a))
        y = -math.cos(math.radians(a))
        p.line([(128 + r1 * x, 108 + r1 * y), (128 + r2 * x, 108 + r2 * y)], CREAM, 7)


def sprout(p):  # self help
    p.line([(128, 214), (128, 124)], CREAM, 10)
    p.poly([(128, 154), (64, 142), (58, 84), (122, 104)], GOLD)
    p.poly([(128, 130), (190, 118), (198, 62), (132, 82)], CREAM)
    p.rect(84, 204, 88, 36, ROSE, 8)


def briefcase(p):  # business
    p.rect(106, 58, 44, 24, CREAM, 8)
    p.rect(118, 68, 20, 14, p.bg_at(70))
    p.rect(52, 80, 152, 112, GOLD, 12)
    p.rect(52, 128, 152, 8, INK)
    p.rect(114, 120, 28, 26, CREAM, 5)


def chart(p):  # business
    for x, y, c in ((58, 150, GOLD), (108, 118, CREAM), (158, 84, BLUE)):
        p.rect(x, y, 38, 206 - y, c, 6)
    p.line([(54, 138), (112, 96), (150, 112), (202, 58)], CREAM, 9)
    p.poly([(214, 46), (190, 52), (206, 74)], CREAM)


def compass(p):  # travel and adventure
    p.circle(128, 128, 78, outline=CREAM, width=14)
    p.poly([(128, 64), (146, 128), (110, 128)], GOLD)
    p.poly([(128, 192), (146, 128), (110, 128)], CREAM)
    p.circle(128, 128, 9, INK)
    for x, y in ((128, 52), (128, 204), (52, 128), (204, 128)):
        p.circle(x, y, 4, CREAM)


def atom(p):  # science
    for turn in (0, 60, 120):
        a = math.radians(turn)
        pts = [(128 + 90 * math.cos(t) * math.cos(a) - 32 * math.sin(t) * math.sin(a),
                128 + 90 * math.cos(t) * math.sin(a) + 32 * math.sin(t) * math.cos(a))
               for t in [i * math.pi / 30 for i in range(61)]]
        p.line(pts, CREAM, 7)
    p.circle(128, 128, 18, GOLD)


def chef(p):  # cooking
    for x, y, r in ((92, 98, 36), (164, 98, 36), (128, 74, 42)):
        p.circle(x, y, r, CREAM)
    p.rect(88, 100, 80, 82, CREAM)
    p.rect(84, 176, 88, 28, (226, 218, 196), 8)
    p.rect(84, 214, 88, 8, GOLD, 4)


def trophy(p):  # sports
    p.poly([(78, 62), (178, 62), (164, 132), (128, 160), (92, 132)], GOLD)
    p.circle(74, 98, 24, outline=GOLD, width=9)
    p.circle(182, 98, 24, outline=GOLD, width=9)
    p.rect(118, 156, 20, 32, GOLD)
    p.rect(88, 186, 80, 20, CREAM, 6)
    p.poly([(128, 78), (134, 96), (152, 96), (138, 107), (143, 124), (128, 114), (113, 124), (118, 107), (104, 96), (122, 96)], CREAM)


AVATARS += [
    (rocket, (30, 40, 90), (14, 18, 50)), (planet, (60, 40, 110), (30, 20, 70)),
    (heart, (140, 60, 100), (90, 34, 70)), (ghost, (60, 70, 100), (32, 36, 60)),
    (bat, (180, 90, 40), (120, 55, 25)), (scroll, (140, 100, 50), (96, 66, 30)),
    (temple, (60, 90, 120), (34, 56, 82)), (castle, (60, 70, 140), (34, 40, 96)),
    (wizard, (100, 50, 130), (60, 28, 90)), (magnifier, (50, 100, 100), (28, 66, 70)),
    (bulb, (40, 70, 110), (22, 40, 70)), (sprout, (50, 110, 80), (28, 76, 56)),
    (briefcase, (60, 80, 100), (34, 48, 66)), (chart, (40, 100, 120), (22, 64, 84)),
    (compass, (130, 90, 60), (90, 58, 36)), (atom, (30, 70, 110), (16, 40, 70)),
    (chef, (150, 70, 70), (100, 40, 44)), (trophy, (60, 100, 70), (34, 66, 44)),
]


def make_avatars():
    out = ROOT / "src" / "images" / "avatars"
    out.mkdir(parents=True, exist_ok=True)
    for n, (draw, top, bottom) in enumerate(AVATARS, 1):
        img = canvas(256, 256, top, bottom)
        p = Pen(img)
        p.bg_at = lambda y, top=top, bottom=bottom: tuple(int(top[i] + (bottom[i] - top[i]) * y / 255) for i in range(3))
        # draw on a 256 grid
        draw(p)
        finish(img, 256, 256, out / f"avatar_{n:02d}.png")
    count = len(AVATARS)
    sheet = Image.new("RGB", (6 * 256, ((count + 5) // 6) * 256))
    for n in range(count):
        sheet.paste(Image.open(out / f"avatar_{n + 1:02d}.png"), ((n % 6) * 256, (n // 6) * 256))
    sheet.save(ROOT / "docs" / "icon-ideas" / "avatars_sheet.png")
    plus = canvas(256, 256, (40, 42, 58), (30, 32, 46))
    p = Pen(plus)
    p.rect(120, 64, 16, 128, (210, 210, 224), 6)
    p.rect(64, 120, 128, 16, (210, 210, 224), 6)
    finish(plus, 256, 256, out / "add_user.png")
    lock = Image.new("RGBA", (64 * SS, 64 * SS), (0, 0, 0, 0))
    q = Pen(lock)
    q.circle(32, 26, 15, outline=CREAM, width=7)
    q.rect(12, 28, 40, 30, CREAM, 6)
    q.circle(32, 42, 5, fill=INK)
    lock.resize((64, 64), Image.LANCZOS).save(ROOT / "src" / "images" / "lock.png")
    tick = Image.new("RGBA", (64 * SS, 64 * SS), (0, 0, 0, 0))
    q = Pen(tick)
    q.circle(32, 32, 30, fill=GOLD)
    q.line([(18, 33), (28, 44), (47, 21)], INK, 8)
    tick.resize((64, 64), Image.LANCZOS).save(ROOT / "src" / "images" / "check.png")
    print("wrote", count, "avatars, the add-user tile and the lock")


# ---------------------------------------------------------------- icon ideas (540 x 405)
W, H = 540, 405


def icon_base():
    img = canvas(W, H, (16, 16, 22), (14, 14, 18))
    big = img
    glow(big, (43, 92, 143), corner=(1.0, 0.0), strength=0.75, reach=1.0)
    return img


def shelf_line(p, x1, x2, y):
    p.rect(x1, y, x2 - x1, 12, CREAM, 6)


def icon_a(lift=0):
    """The six books on a shelf. lift moves the picture up, to leave room for the name."""
    img = icon_base(); p = Pen(img)
    books = [(GOLD, 52, 150), (BLUE, 42, 190), (CREAM, 58, 125), (GOLD, 46, 170), (BLUE, 54, 205), (ROSE, 42, 140)]
    x = 118
    for colour, w, h in books:
        p.rect(x, 300 - lift - h, w, h, colour, 7)
        p.rect(x + 8, 300 - lift - h + 22, w - 16, 7, INK, 3)
        x += w + 8
    shelf_line(p, 90, 450, 298 - lift)
    return img


def icon_b():
    img = icon_base(); p = Pen(img)
    p.poly([(270, 60), (110, 190), (430, 190)], GOLD)
    p.poly([(270, 100), (160, 190), (380, 190)], (22, 24, 34))
    p.rect(150, 190, 240, 140, GOLD, 8)
    p.rect(172, 190, 196, 120, (22, 24, 34), 4)
    for x, c, h in ((190, CREAM, 84), (226, BLUE, 100), (262, GOLD, 74), (298, ROSE, 94)):
        p.rect(x, 310 - h, 28, h, c, 5)
    return img


def icon_c():
    img = icon_base(); p = Pen(img)
    p.rect(172, 200, 196, 124, CREAM, 14)
    p.line([(270, 200), (270, 324)], GOLD, 7)
    p.arc(270, 236, 140, 180, 360, GOLD, 24)
    p.rect(112, 214, 46, 96, (255, 224, 120), 18)
    p.rect(382, 214, 46, 96, (255, 224, 120), 18)
    return img


def icon_d():
    img = icon_base(); p = Pen(img)
    p.poly([(270, 332), (118, 300), (118, 196), (270, 226)], CREAM)
    p.poly([(270, 332), (422, 300), (422, 196), (270, 226)], (226, 218, 196))
    p.line([(270, 226), (270, 332)], GOLD, 7)
    for r, a in ((70, 255), (112, 200), (154, 140)):
        colour = tuple(int(GOLD[i] * a / 255 + 16 * (1 - a / 255)) for i in range(3))
        p.arc(270, 200, r, 235, 305, colour, 14)
    return img


def icon_e():
    img = icon_base(); p = Pen(img)
    p.rect(140, 78, 70, 240, GOLD, 12)
    p.rect(330, 78, 70, 240, BLUE, 12)
    p.rect(206, 176, 128, 50, CREAM, 10)
    p.rect(158, 98, 34, 8, INK, 4); p.rect(348, 98, 34, 8, INK, 4)
    shelf_line(p, 104, 436, 328)
    return img


def icon_f():
    img = icon_base(); p = Pen(img)
    heights = [60, 110, 170, 120, 210, 150, 90, 190, 130, 70]
    colours = [GOLD, CREAM, BLUE, GOLD, CREAM, BLUE, GOLD, CREAM, BLUE, GOLD]
    x = 98
    for h, c in zip(heights, colours):
        p.rect(x, 300 - h, 30, h, c, 9)
        x += 38
    shelf_line(p, 80, 460, 298)
    return img


def make_icons():
    out = ROOT / "docs" / "icon-ideas"
    out.mkdir(parents=True, exist_ok=True)
    for key, fn in zip("abcdef", (icon_a, icon_b, icon_c, icon_d, icon_e, icon_f)):
        finish(fn(), W, H, out / f"icon_{key}.png")
    print("wrote 6 icon ideas")


# ---------------------------------------------------------------- app icon and splash (design A)
def make_appicon():
    from PIL import ImageFont
    images = ROOT / "src" / "images"
    icon = icon_a(lift=34).resize((W, H), Image.LANCZOS)
    # the app's name under the shelf, so the tile says what it is
    draw = ImageDraw.Draw(icon)
    name_font = ImageFont.load_default(size=62)
    name_width = draw.textlength("Homeshelf", font=name_font)
    draw.text(((W - name_width) / 2, 318), "Homeshelf", fill=CREAM, font=name_font)
    icon.save(images / "icon_focus_fhd.png")
    # the README shows this copy; GitHub caches README pictures by address, so if the icon
    # changes, give the copy a new file name and update the README to match
    icon.save(ROOT / "docs" / "homeshelf-icon.png")
    icon.resize((290, 218), Image.LANCZOS).save(images / "icon_focus_hd.png")
    # the SD tile is wider than tall: put the icon on a matching dark panel
    sd = Image.new("RGB", (246, 140), (14, 14, 18))
    small = icon.resize((187, 140), Image.LANCZOS)
    sd.paste(small, ((246 - 187) // 2, 0))
    sd.save(images / "icon_focus_sd.png")

    splash = canvas(1920, 1080, (16, 16, 22), (14, 14, 18))
    glow(splash, (43, 92, 143), corner=(1.0, 0.0), strength=0.75, reach=1.0)
    p = Pen(splash)
    scale = 1.0
    books = [(GOLD, 52, 150), (BLUE, 42, 190), (CREAM, 58, 125), (GOLD, 46, 170), (BLUE, 54, 205), (ROSE, 42, 140)]
    total = sum(b[1] for b in books) + 8 * (len(books) - 1)
    x, base = (1920 - total * 1.6) / 2, 560
    for colour, w, h in books:
        p.rect(x, base - h * 1.6, w * 1.6, h * 1.6, colour, 11)
        p.rect(x + 12, base - h * 1.6 + 34, w * 1.6 - 24, 11, INK, 5)
        x += (w + 8) * 1.6
    p.rect((1920 - total * 1.6) / 2 - 40, base - 2, total * 1.6 + 80, 18, CREAM, 9)
    small = splash.resize((1920, 1080), Image.LANCZOS)
    draw = ImageDraw.Draw(small)
    font = ImageFont.load_default(size=96)
    text = "Homeshelf"
    width = draw.textlength(text, font=font)
    draw.text(((1920 - width) / 2, 640), text, fill=CREAM, font=font)
    small.save(images / "splash_fhd.png")
    small.resize((1280, 720), Image.LANCZOS).save(images / "splash_hd.png")
    print("wrote the app icon (3 sizes) and the splash screen (2 sizes)")


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else ""
    (ROOT / "docs" / "icon-ideas").mkdir(parents=True, exist_ok=True)
    if what == "avatars": make_avatars()
    elif what == "icons": make_icons()
    elif what == "appicon": make_appicon()
    else: sys.exit(__doc__)
