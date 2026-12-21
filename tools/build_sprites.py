"""Crea hojas de reserva y describe las hojas de sprites del juego.

Las hojas pulidas que ya están en assets se conservan. Si falta una de las
hojas principales, se genera una versión de reserva con primitivas de píxel.
"""

from __future__ import annotations

import json
import math
import struct
import zlib
from dataclasses import dataclass
from pathlib import Path


PALETTE = tuple(bytes.fromhex(c) for c in (
    "000000", "2b335f", "7e2072", "19959c", "8b4852", "395c98", "a9c1ff", "eeeeee",
    "d4186c", "d38441", "e9c35b", "70c6a9", "7696de", "a3a3a3", "ff9798", "edc7b0",
))
INK = 1
FRAME_NAMES = (
    "idle_0", "idle_1", "walk_0", "walk_1", "walk_2", "walk_3", "jump", "crouch",
    "guard", "punch_wind", "punch_hit", "kick", "special_wind", "special_hit", "hit", "ko",
)
MODERN_FRAME_NAMES = (
    "idle_0", "idle_1", "walk_0", "walk_1", "walk_2", "walk_3", "jump", "crouch",
    "guard", "punch_wind", "punch_mid", "punch_hit", "kick_wind", "kick_mid", "kick_hit", "ko",
)
SIZE = 64
ROOT = Path(__file__).resolve().parents[1]
DESTINATION = ROOT / "calvitos" / "assets" / "sprites"


@dataclass(frozen=True)
class Colors:
    skin_dark: int
    skin: int
    skin_light: int
    hair_dark: int
    hair: int
    hair_light: int
    cloth_dark: int
    cloth: int
    cloth_light: int
    trim: int
    accent: int


COLORS = {
    "calvete": Colors(4, 9, 15, 1, 4, 9, 4, 8, 9, 10, 7),
    "calvito": Colors(4, 15, 7, 1, 5, 6, 1, 3, 11, 10, 7),
    "chispa": Colors(4, 15, 7, 4, 9, 10, 4, 9, 10, 8, 7),
    "bigotes": Colors(4, 9, 15, 5, 13, 7, 2, 2, 8, 10, 7),
    "tornillo": Colors(4, 9, 15, 4, 9, 10, 1, 5, 12, 9, 10),
    "sombra": Colors(4, 13, 15, 1, 1, 5, 1, 5, 12, 3, 6),
    "brava": Colors(4, 9, 15, 4, 9, 10, 1, 2, 13, 10, 14),
    "rayo": Colors(4, 9, 15, 5, 10, 7, 1, 5, 12, 3, 7),
}
IMPORTED_FIGHTERS = ("tung_tung_sahur",)


class Canvas:
    def __init__(self, width: int, height: int, background: int = 0):
        self.width, self.height = width, height
        self.pixels = [bytearray([background]) * width for _ in range(height)]

    def dot(self, x, y, color):
        x, y = round(x), round(y)
        if 0 <= x < self.width and 0 <= y < self.height:
            self.pixels[y][x] = color

    def line(self, a, b, color):
        x, y = map(round, a)
        end_x, end_y = map(round, b)
        dx, dy = abs(end_x - x), -abs(end_y - y)
        sx, sy = (1 if x < end_x else -1), (1 if y < end_y else -1)
        error = dx + dy
        while True:
            self.dot(x, y, color)
            if x == end_x and y == end_y:
                break
            twice = 2 * error
            if twice >= dy:
                error += dy
                x += sx
            if twice <= dx:
                error += dx
                y += sy

    def polygon(self, points, color, outline=INK):
        points = [(round(x), round(y)) for x, y in points]
        for y in range(max(0, min(p[1] for p in points)), min(self.height, max(p[1] for p in points) + 1)):
            crossings = []
            for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1]):
                if min(y1, y2) <= y < max(y1, y2):
                    crossings.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            crossings.sort()
            for left, right in zip(crossings[::2], crossings[1::2]):
                for x in range(math.ceil(left), math.floor(right) + 1):
                    self.dot(x, y, color)
        edge = color if outline is None else outline
        for a, b in zip(points, points[1:] + points[:1]):
            self.line(a, b, edge)

    def ellipse(self, x, y, rx, ry, color, outline=INK):
        rx, ry = max(1, round(rx)), max(1, round(ry))
        x, y = round(x), round(y)
        for dy in range(-ry, ry + 1):
            span = int(rx * math.sqrt(max(0, 1 - (dy / ry) ** 2)))
            for dx in range(-span, span + 1):
                edge = ((dx / rx) ** 2 + (dy / ry) ** 2 >= 0.62)
                self.dot(x + dx, y + dy, outline if outline is not None and edge else color)

    def paste(self, other, x, y):
        for dy, row in enumerate(other.pixels):
            for dx, color in enumerate(row):
                self.dot(x + dx, y + dy, color)

    def save(self, path):
        def chunk(kind, data):
            return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

        raw = b"".join(b"\0" + bytes(row) for row in self.pixels)
        # PNG indexado. El negro del índice 0 funciona como colkey en Pyxel.
        data = b"\x89PNG\r\n\x1a\n"
        data += chunk(b"IHDR", struct.pack(">IIBBBBB", self.width, self.height, 8, 3, 0, 0, 0))
        data += chunk(b"PLTE", b"".join(PALETTE))
        data += chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")
        path.write_bytes(data)


class Pen:
    """Traslada el torso y sus detalles para cada pose."""

    def __init__(self, canvas, dx=0, dy=0):
        self.canvas, self.dx, self.dy = canvas, dx, dy

    def pt(self, point):
        return point[0] + self.dx, point[1] + self.dy

    def poly(self, points, color, outline=INK):
        self.canvas.polygon([self.pt(p) for p in points], color, outline)

    def line(self, a, b, color):
        self.canvas.line(self.pt(a), self.pt(b), color)

    def ellipse(self, x, y, rx, ry, color, outline=INK):
        self.canvas.ellipse(x + self.dx, y + self.dy, rx, ry, color, outline)


def segment(canvas, a, b, start_width, end_width, base, shadow, light):
    """Extremidad angular con volumen y una franja de luz."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = max(1, math.hypot(dx, dy))
    nx, ny = -dy / length, dx / length
    def offset(p, w):
        return p[0] + nx * w, p[1] + ny * w
    canvas.polygon([offset(a, start_width), offset(b, end_width), offset(b, -end_width), offset(a, -start_width)], base)
    canvas.line(offset(a, start_width - 1), offset(b, end_width - 1), shadow)
    if length > 4:
        canvas.line(offset(a, -start_width + 1), offset(b, -end_width + 1), light)


def shoe(canvas, x, y, c, heavy=False):
    w = 2 if heavy else 0
    canvas.polygon([(x-4-w,y-4),(x+2,y-5),(x+5,y-2),(x+9+w,y-1),(x+10+w,y+2),(x-5-w,y+2)], c.cloth_dark)
    canvas.polygon([(x-3-w,y-3),(x+1,y-4),(x+4,y-1),(x+8+w,y),(x+8+w,y+1),(x-4-w,y+1)], c.cloth, None)
    canvas.line((x-3-w,y+1),(x+9+w,y+1),c.trim)
    canvas.line((x+1,y-3),(x+4,y-2),c.accent)
    canvas.dot(x-2,y-3,c.cloth_light)


def leg(canvas, hip, knee, ankle, c, heavy=False):
    width = 4 if heavy else 3
    segment(canvas, hip, knee, width+1, width, c.cloth, c.cloth_dark, c.cloth_light)
    canvas.ellipse(*knee, width, width-1, c.trim)
    segment(canvas, knee, ankle, width-1, width-1, c.cloth_dark, INK, c.cloth_light)
    canvas.line((ankle[0]-2,ankle[1]-3),(ankle[0]+2,ankle[1]-2),c.trim)
    shoe(canvas, *ankle, c, heavy)


def arm(pen, shoulder, elbow, hand, c, heavy=False, glove=True, back=False):
    cv = pen.canvas
    a, b, h = map(pen.pt, (shoulder, elbow, hand))
    width = 4 if heavy else 3
    segment(cv, a, b, width, width-1, c.skin, c.skin_dark, c.skin_light)
    segment(cv, b, h, width-1, width-1, c.skin, c.skin_dark, c.skin_light)
    # Puño y borde de la muñequera.
    cv.ellipse(h[0]-2, h[1]+1, width, width-1, c.trim)
    cv.ellipse(h[0]+1, h[1]-1, width+2, width+1, c.cloth_dark if back else c.cloth)
    cv.line((h[0]-1,h[1]-3),(h[0]+2,h[1]-3),c.cloth_light)
    cv.dot(h[0]+3,h[1]-2,c.accent)


def torso(p, c, name):
    wide = 2 if name in ("calvete", "bigotes", "tornillo", "brava") else 0
    p.poly([(25-wide,29),(30,26),(37,27),(40+wide,30),(40+wide,37),(37,44),(27,44),(24-wide,36)], c.cloth_dark)
    p.poly([(26-wide,30),(31,28),(37,29),(39+wide,31),(37,39),(35,42),(28,41),(26-wide,35)], c.cloth, None)
    p.poly([(27-wide,30),(31,28),(35,29),(29,33),(28,39),(26-wide,35)], c.cloth_light, None)
    p.line((31,30),(35,31),c.accent)
    p.poly([(27,40),(37,40),(38,43),(35,45),(27,44)], c.trim)
    p.poly([(31,40),(35,40),(36,43),(32,44),(30,42)], c.accent)
    if name == "calvete":
        p.poly([(30,30),(35,30),(37,34),(34,38),(30,36),(29,33)],c.trim)
        p.line((31,32),(35,35),c.cloth_dark)
        p.line((35,32),(31,35),c.cloth_dark)
    elif name == "calvito":
        p.poly([(30,28),(33,33),(30,38),(29,41),(27,38),(28,30)],c.accent)
        p.line((34,32),(36,34),c.trim)
    elif name == "chispa":
        p.poly([(32,29),(36,33),(35,37),(32,39),(29,36),(30,33),(32,35)],8)
        p.poly([(33,33),(34,36),(32,37),(31,36)],10,None)
        p.line((27,32),(28,38),c.trim)
    elif name == "bigotes":
        p.poly([(30,28),(33,32),(31,37),(29,40),(28,34)],c.trim)
        p.line((36,30),(38,34),c.accent)
        p.ellipse(36,37,1,1,c.trim,None)
    elif name == "tornillo":
        p.poly([(27,29),(30,29),(32,36),(36,29),(39,30),(37,39),(28,39)],c.cloth_dark)
        p.line((29,30),(31,34),c.trim)
        p.line((37,30),(35,34),c.trim)
        p.ellipse(33,36,2,2,c.trim)
        p.ellipse(33,36,1,1,c.accent,None)
    elif name == "sombra":
        p.poly([(25,29),(31,27),(37,29),(40,32),(34,33),(29,31),(25,33)],c.trim)
        p.line((31,34),(29,39),c.cloth_light)
    elif name == "brava":
        p.poly([(29,29),(33,31),(37,29),(36,35),(33,38),(29,34)],c.accent)
        p.poly([(30,31),(33,33),(36,31),(33,36)],c.trim,None)
    elif name == "rayo":
        p.poly([(34,29),(30,35),(33,35),(31,39),(37,32),(34,32)],c.accent)


def head(p, c, name):
    # Cuello, oreja y cara de perfil.
    p.poly([(29,24),(36,24),(38,29),(33,31),(28,28)],c.skin_dark)
    p.poly([(28,13),(34,11),(39,14),(40,18),(43,20),(40,22),(40,25),(36,27),(31,26),(27,22),(26,17)],c.skin)
    p.poly([(28,17),(31,16),(31,22),(35,25),(39,24),(36,27),(31,25),(27,22)],c.skin_dark,None)
    p.line((34,15),(38,16),c.skin_light)
    p.ellipse(28,20,2,3,c.skin)
    p.line((28,20),(29,21),c.skin_dark)
    p.line((35,17),(39,18),INK)
    p.line((36,19),(38,19),7)
    p.line((38,19),(38,20),INK)
    p.line((36,24),(39,24),c.skin_dark)
    if name == "calvete":
        p.poly([(26,19),(24,16),(26,12),(30,9),(35,9),(39,12),(40,16),(35,14),(30,15),(28,19)],c.hair_dark)
        p.poly([(26,15),(28,12),(33,10),(37,12),(32,12),(28,16)],c.hair,None)
        p.poly([(25,16),(39,14),(40,16),(27,19),(24,18)],c.trim)
        p.line((28,16),(35,15),c.accent)
    elif name == "calvito":
        p.poly([(26,16),(27,12),(31,10),(36,10),(40,13),(39,15),(35,13),(29,15)],c.skin)
        p.line((29,12),(34,11),c.skin_light)
        p.line((27,14),(29,12),c.skin_light)
        p.poly([(26,16),(24,15),(23,17),(25,18),(27,18)],c.cloth)
    elif name == "chispa":
        p.poly([(27,15),(23,19),(22,24),(17,26),(14,24),(19,20),(20,15),(24,12)],c.hair)
        p.poly([(20,20),(17,23),(21,22),(24,17)],c.hair_light,None)
        p.poly([(25,18),(25,12),(28,9),(28,5),(32,8),(35,4),(36,9),(40,7),(39,13),(41,16),(35,14),(30,16),(28,20)],c.hair)
        p.poly([(28,13),(30,9),(31,11),(34,7),(34,12),(37,10),(35,14)],c.hair_light,None)
        p.line((25,16),(29,15),c.trim)
    elif name == "bigotes":
        p.poly([(25,18),(24,14),(27,11),(31,9),(37,10),(40,13),(38,15),(33,13),(29,15),(28,19)],c.hair)
        p.line((27,13),(33,11),c.hair_light)
        p.poly([(32,22),(35,20),(38,22),(41,21),(44,18),(45,20),(44,24),(41,26),(37,25),(35,24),(32,25),(29,23),(29,20)],c.hair)
        p.line((31,22),(34,22),c.hair_light)
        p.line((39,23),(42,23),c.hair_light)
    elif name == "tornillo":
        p.poly([(24,18),(24,13),(27,10),(30,9),(31,6),(35,6),(37,10),(40,12),(41,16),(36,15),(29,17)],c.hair_dark)
        p.poly([(25,14),(29,11),(36,10),(40,13),(35,12),(29,15)],c.hair,None)
        p.line((31,8),(34,8),c.hair_light)
        p.ellipse(27,16,2,2,c.trim)
        p.line((26,16),(28,16),c.cloth_dark)
    elif name == "sombra":
        p.poly([(24,22),(22,15),(25,9),(30,6),(36,7),(41,12),(42,17),(38,15),(34,13),(29,15),(28,23)],c.cloth)
        p.poly([(24,15),(27,10),(32,8),(36,9),(29,12),(26,19)],c.cloth_light,None)
        p.poly([(29,18),(34,15),(40,16),(41,21),(37,24),(30,23)],INK)
        p.line((35,18),(39,18),c.accent)
        p.line((31,23),(38,24),c.trim)
    elif name == "brava":
        p.ellipse(24,12,5,5,c.hair_dark)
        p.ellipse(23,11,3,3,c.hair)
        p.poly([(25,19),(25,13),(29,10),(34,9),(39,12),(40,15),(36,13),(31,15),(28,19)],c.hair)
        p.line((27,13),(33,11),c.hair_light)
        p.line((26,16),(39,13),c.trim)
        p.ellipse(28,23,1,2,c.trim)
    elif name == "rayo":
        p.poly([(25,19),(24,14),(27,12),(27,9),(30,11),(33,5),(34,10),(39,7),(38,11),(42,12),(39,15),(31,15),(28,20)],c.hair)
        p.poly([(28,13),(30,11),(32,8),(32,12),(37,10),(35,13)],c.hair_light,None)
        p.line((25,17),(29,16),c.trim)


def pose(name, frame):
    c = COLORS[name]
    cv = Canvas(SIZE, SIZE)
    heavy = name in ("bigotes", "tornillo", "brava")
    dx, dy = 0, 0
    back_leg = ((29,43),(25,51),(23,58))
    front_leg = ((35,43),(39,51),(40,58))
    back_arm = ((26,31),(23,37),(28,39))
    front_arm = ((38,31),(40,36),(42,33))
    if frame == "idle_1":
        dy = 1
    elif frame.startswith("walk_"):
        phase = int(frame[-1])
        stride = (0, 5, 0, -5)[phase]
        dy = (0, -1, 0, -1)[phase]
        back_leg = ((29,43+dy),(25-stride//2,51),(25-stride,58-(2 if phase==3 else 0)))
        front_leg = ((35,43+dy),(38+stride//2,51),(39+stride,58-(2 if phase==1 else 0)))
        back_arm = ((26,31),(23+stride//2,36),(28+stride,38))
        front_arm = ((38,31),(40-stride//2,35),(42-stride,33))
    elif frame == "jump":
        dy = -1
        back_leg = ((29,42),(23,48),(21,53))
        front_leg = ((35,42),(41,46),(42,52))
        back_arm = ((26,30),(22,33),(23,29))
        front_arm = ((38,30),(42,27),(44,24))
    elif frame == "crouch":
        dx, dy = 3, 9
        back_leg = ((31,51),(23,54),(26,58))
        front_leg = ((38,51),(44,54),(40,58))
    elif frame == "guard":
        dx, dy = 1, 1
        back_arm = ((26,31),(29,36),(36,31))
        front_arm = ((38,31),(41,35),(43,27))
    elif frame == "punch_wind":
        dx = -1
        front_arm = ((38,31),(38,37),(37,31))
    elif frame == "punch_hit":
        dx = 3
        back_arm = ((26,31),(21,35),(24,38))
        front_arm = ((38,31),(46,31),(52,30))
    elif frame == "kick":
        dx = 1
        back_leg = ((29,43),(27,51),(26,58))
        front_leg = ((35,43),(43,45),(49,43))
        front_arm = ((38,31),(40,35),(42,32))
    elif frame == "special_wind":
        dx, dy = -2, 1
        back_arm = ((26,31),(23,34),(29,33))
        front_arm = ((38,31),(39,36),(38,30))
    elif frame == "special_hit":
        dx = 2
        if name in ("chispa", "brava", "bigotes"):
            back_arm = ((26,31),(22,32),(19,30))
            front_arm = ((38,31),(43,32),(46,30))
        elif name == "tornillo":
            dy = 5
            front_arm = ((38,31),(44,37),(47,42))
            back_arm = ((26,31),(24,35),(27,38))
        elif name == "sombra":
            dx, dy = 3, 2
            front_arm = ((38,31),(45,33),(49,32))
        else:
            front_arm = ((38,31),(45,31),(51,30))
            back_arm = ((26,31),(22,35),(25,37))
    elif frame == "hit":
        dx, dy = -3, 2
        front_arm = ((38,31),(41,36),(44,38))
        back_arm = ((26,31),(22,34),(19,33))

    if frame == "ko":
        standing = pose(name, "hit")
        for y, row in enumerate(standing.pixels):
            for x, color in enumerate(row):
                if color:
                    cv.dot(5 + (62-y)*0.95, 44 + (x-28)*0.70, color)
        return cv

    leg(cv, *back_leg, c, heavy)
    leg(cv, *front_leg, c, heavy)
    p = Pen(cv, dx, dy)
    if name == "bigotes":
        p.poly([(25,29),(29,30),(29,42),(26,49),(20,48),(23,42)],c.cloth_dark)
        p.line((24,35),(22,46),c.trim)
    elif name == "sombra":
        p.poly([(27,28),(29,34),(25,42),(18,45),(21,38),(19,39),(23,31)],c.cloth_dark)
        p.line((24,32),(21,40),c.cloth_light)
    elif name == "brava":
        p.poly([(26,16),(23,19),(23,24),(20,27),(22,31),(25,29),(26,25),(28,21)],c.hair_dark)
        for bx, by in ((24,22),(23,25),(22,28)):
            p.ellipse(bx,by,2,2,c.hair)
            p.line((bx-1,by-1),(bx,by-1),c.hair_light)
        p.line((20,30),(23,31),c.trim)
    arm(p, *back_arm, c, heavy, back=True)
    if name == "sombra":
        p.poly([(27,27),(23,28),(18,26),(13,28),(18,30),(22,30),(26,33)],c.trim)
        p.line((16,28),(22,29),c.accent)
    torso(p, c, name)
    if name in ("tornillo", "bigotes", "brava"):
        p.poly([(25,29),(28,27),(31,29),(28,32),(24,33)],c.cloth_light)
        p.line((25,30),(28,29),c.trim)
    elif name == "rayo":
        p.line((26,34),(28,33),c.accent)
        p.line((26,36),(28,35),c.accent)
    head(p, c, name)
    arm(p, *front_arm, c, heavy)
    # Las proporciones distinguen al peso pesado y a los luchadores ligeros.
    width = {"calvete": 1.05, "calvito": 0.90, "chispa": 0.94, "bigotes": 1.12,
             "tornillo": 1.22, "sombra": 0.88, "brava": 1.10, "rayo": 0.96}[name]
    if width == 1:
        return cv
    shaped = Canvas(SIZE, SIZE)
    for y, row in enumerate(cv.pixels):
        for x in range(SIZE):
            source_x = round(32 + (x - 32) / width)
            if 0 <= source_x < SIZE:
                shaped.dot(x, y, row[source_x])
    return shaped


def main():
    DESTINATION.mkdir(parents=True, exist_ok=True)
    for name in COLORS:
        target = DESTINATION / f"{name}.png"
        if target.exists():
            continue
        sheet = Canvas(256, 256)
        for index, frame in enumerate(FRAME_NAMES):
            sheet.paste(pose(name, frame), (index % 4) * SIZE, (index // 4) * SIZE)
        sheet.save(target)
    manifest = {
        "cell_size": [SIZE, SIZE], "anchor": [32, 61], "columns": 4,
        "transparent_index": 0, "frames": FRAME_NAMES,
        "modern_frames": MODERN_FRAME_NAMES,
        "fighters": tuple(COLORS) + IMPORTED_FIGHTERS,
        "modern_fighters": tuple(COLORS), "legacy_fighters": IMPORTED_FIGHTERS,
    }
    (DESTINATION / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
