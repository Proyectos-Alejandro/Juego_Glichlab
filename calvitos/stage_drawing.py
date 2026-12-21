"""Ilustraciones de fondo y animaciones ambientales de los escenarios."""

from functools import lru_cache
from math import sin
from pathlib import Path

import pyxel

from .content import STAGES
from .stage_layouts import STAGE_LIGHTS

MAP_DIR = Path(__file__).parent / "assets" / "maps"
WIDTH, HEIGHT = 384, 224


@lru_cache(maxsize=8)
def stage_image(kind: str) -> pyxel.Image:
    image = pyxel.Image(WIDTH, HEIGHT)
    image.load(0, 0, str(MAP_DIR / f"{kind}.png"))
    return image


def _rain(tick: int, rooftop: bool) -> None:
    for i in range(44 if rooftop else 32):
        x = (i * 71 + tick * (2 if rooftop else 1)) % WIDTH
        y = 30 + (i * 37 + tick * 4) % 121
        pyxel.line(x, y, x - 2, y + 5, 6 if i % 4 == 0 else 5)
    for i in range(7):
        x, y = 23 + i * 54, 173 + (i % 3) * 13
        phase = (tick // 3 + i * 7) % 18
        if phase < 8:
            radius = phase // 2 + 1
            pyxel.line(x - radius, y, x + radius, y, 6)
            if phase > 3:
                pyxel.pset(x - radius - 1, y - 1, 5)
                pyxel.pset(x + radius + 1, y - 1, 5)


def _ambient(kind: str, tick: int) -> None:
    lights = STAGE_LIGHTS[kind]
    for i, (x, y) in enumerate(lights):
        phase = (tick // 5 + i * 3) % 16
        if kind in ("street", "rooftop"):
            if phase < 12:
                pyxel.pset(x, y, 12 if kind == "street" else 10)
        elif kind == "industrial":
            pyxel.circ(x, y, 2, 10 if phase < 8 else 8)
        elif kind == "forest":
            pyxel.pset(x, y, 7 if phase < 7 else 10)
        else:
            pyxel.rect(x - 1, y - 2, 2, 4, 10 if phase < 11 else 9)
            if phase in (0, 1, 2):
                pyxel.pset(x - 1, y - 2, 7)

    if kind in ("street", "rooftop"):
        _rain(tick, kind == "rooftop")
    elif kind == "industrial":
        for i, (x, top) in enumerate(((28, 89), (120, 105), (229, 124), (330, 89))):
            for j in range(3):
                age = (tick // 2 + j * 10 + i * 3) % 30
                xx, yy = x + age // 2, top - age
                pyxel.line(xx - 2, yy, xx + age // 8 + 1, yy, 5)
                pyxel.pset(xx - 1, yy - 1, 13)
    elif kind == "market":
        for i, x in enumerate((35, 136, 238, 333)):
            for j in range(3):
                age = (tick // 3 + j * 7 + i * 4) % 21
                xx, yy = x + int(3 * sin(age / 4)), 92 - age
                pyxel.line(xx, yy, xx + 2, yy - 1, 6 if age < 8 else 5)
    elif kind == "coast":
        for i in range(22):
            x = (i * 47 + tick // (3 + i % 3)) % WIDTH
            y = 102 + (i * 11) % 41
            pyxel.line(x, y, x + 3 + i % 6, y, 7 if i % 5 == 0 else 12)
    elif kind == "festival":
        for i in range(15):
            x = int((i * 53 + tick // 3 + 5 * sin((tick + i * 8) / 18)) % WIDTH)
            y = 35 + (i * 17 + tick // 4) % 113
            pyxel.line(x, y, x + 1, y + 1, (9, 10, 8)[i % 3])
    elif kind == "forest":
        for i in range(8):
            x = (i * 57 + tick // 12) % WIDTH
            y = 132 + (i % 3) * 4
            pyxel.line(x, y, x + 7, y, 5)
        for i in range(18):
            x = int((i * 43 + 8 * sin((tick + i * 15) / 36)) % WIDTH)
            y = int(64 + (i * 13) % 83 + 4 * sin((tick + i * 7) / 21))
            if (tick // 8 + i) % 7 < 4:
                pyxel.pset(x, y, 10 if i % 2 else 11)
    else:
        if kind == "dojo":
            for i, x in enumerate((17, 366)):
                sway = int(2 * sin((tick + i * 15) / 18))
                pyxel.line(x, 83, x + sway, 96, 8)
                pyxel.line(x + 1, 83, x + 1 + sway, 95, 9)
        for i in range(12):
            x = (i * 37 + tick // 5) % WIDTH
            y = 45 + (i * 19 + tick // 9) % 100
            pyxel.pset(x, y, 9 if kind == "dojo" else 10)


def draw_stage(stage_index: int) -> None:
    kind = STAGES[stage_index].kind
    pyxel.blt(0, 0, stage_image(kind), 0, 0, WIDTH, HEIGHT)
    _ambient(kind, pyxel.frame_count)


@lru_cache(maxsize=32)
def _thumbnail(kind: str, width: int, height: int) -> pyxel.Image:
    source = stage_image(kind)
    result = pyxel.Image(width, height)
    for y in range(height):
        sy = 24 + y * 152 // height
        for x in range(width):
            result.pset(x, y, source.pget(x * WIDTH // width, sy))
    return result


def draw_stage_preview(stage_index: int, x: int, y: int, width: int, height: int) -> None:
    kind = STAGES[stage_index].kind
    pyxel.blt(x, y, _thumbnail(kind, width, height), 0, 0, width, height)
    pyxel.rectb(x, y, width, height, 7)
