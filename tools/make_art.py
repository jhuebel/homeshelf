#!/usr/bin/env python3
"""Draw the app's own PNG art (icons, button circle, glow overlay) into src/images/."""
import math, struct, zlib
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "src" / "images"


def write_png(name, width, height, pixel):
    rows = bytearray()
    for y in range(height):
        rows.append(0)
        for x in range(width):
            rows += bytes(pixel(x, y))
    chunk = lambda kind, data: struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    header = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    (OUT / name).write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(bytes(rows), 9)) + chunk(b"IEND", b""))


def icon(name, inside, size=96):
    """White shape; inside(x, y) works on a 0..1 square. 4x4 samples per pixel for smooth edges."""
    def pixel(px, py):
        hits = sum(inside((px + (i + 0.5) / 4) / size, (py + (j + 0.5) / 4) / size) for i in range(4) for j in range(4))
        return (255, 255, 255, hits * 255 // 16)
    write_png(name, size, size, pixel)


def box(x, y, left, top, right, bottom):
    return left <= x <= right and top <= y <= bottom


def triangle(x, y, a, b, c):
    def side(p, q):
        return (q[0] - p[0]) * (y - p[1]) - (q[1] - p[1]) * (x - p[0])
    d = (side(a, b), side(b, c), side(c, a))
    return all(v >= 0 for v in d) or all(v <= 0 for v in d)


def play(x, y):
    return triangle(x, y, (0.28, 0.18), (0.28, 0.82), (0.82, 0.5))


def pause(x, y):
    return box(x, y, 0.26, 0.2, 0.42, 0.8) or box(x, y, 0.58, 0.2, 0.74, 0.8)


def next_chapter(x, y):
    return triangle(x, y, (0.22, 0.22), (0.22, 0.78), (0.66, 0.5)) or box(x, y, 0.66, 0.22, 0.76, 0.78)


def previous_chapter(x, y):
    return next_chapter(1 - x, y)


def skip_forward(x, y):
    # circular arrow, open at the top, head pointing clockwise
    dx, dy = x - 0.5, y - 0.53
    r, angle = math.hypot(dx, dy), math.degrees(math.atan2(dx, -dy)) % 360
    ring = 0.36 <= r <= 0.43 and not (angle > 315 or angle < 5)
    return ring or triangle(x, y, (0.47, 0.01), (0.47, 0.27), (0.66, 0.14))


def skip_back(x, y):
    return skip_forward(1 - x, y)


def chapters(x, y):
    return any(box(x, y, 0.18, t, 0.28, t + 0.09) or box(x, y, 0.36, t, 0.84, t + 0.09) for t in (0.24, 0.455, 0.67))


def bookmark(x, y):
    outer = box(x, y, 0.27, 0.14, 0.73, 0.86) and not triangle(x, y, (0.27, 0.87), (0.73, 0.87), (0.5, 0.66))
    inner = box(x, y, 0.35, 0.22, 0.65, 0.69) and not triangle(x, y, (0.3, 0.74), (0.7, 0.74), (0.5, 0.55))
    return outer and not inner


def moon(x, y):
    return math.hypot(x - 0.48, y - 0.52) <= 0.34 and math.hypot(x - 0.65, y - 0.37) > 0.29


def stop(x, y):
    return box(x, y, 0.27, 0.27, 0.73, 0.73)


def circle(x, y):
    return math.hypot(x - 0.5, y - 0.5) <= 0.49


def vignette(px, py, width=480, height=270):
    """Clear near the top right, fading to the solid base colour further away."""
    d = math.hypot((px - width * 0.92) / width, (py - height * 0.05) / height * 0.9)
    t = min(1.0, max(0.0, (d - 0.05) / 0.62))
    t = t * t * (3 - 2 * t)
    return (16, 16, 20, int(255 * (0.15 + 0.85 * t)))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for shape in (play, pause, next_chapter, previous_chapter, skip_forward, skip_back, chapters, bookmark, moon, stop):
        icon(shape.__name__ + ".png", shape)
    icon("circle.png", circle, 160)
    write_png("vignette.png", 480, 270, vignette)
    print("wrote", len(list(OUT.glob("*.png"))), "images to", OUT)
