"""Estaciones, orbes y señales de bonificaciones dibujadas en píxeles."""

import pyxel

from .arena import ArenaState, EFFECT_COLORS, EFFECT_LABELS, Station
from .components import Fighter


def _icon(x: int, y: int, kind: str, color: int) -> None:
    if kind == "heal":
        pyxel.rect(x - 1, y - 4, 3, 9, color)
        pyxel.rect(x - 4, y - 1, 9, 3, color)
    elif kind == "speed":
        pyxel.line(x - 4, y - 3, x, y, color)
        pyxel.line(x, y, x - 4, y + 3, color)
        pyxel.line(x, y - 3, x + 4, y, color)
        pyxel.line(x + 4, y, x, y + 3, color)
    elif kind == "power":
        pyxel.line(x, y - 4, x + 4, y, color)
        pyxel.line(x + 4, y, x, y + 4, color)
        pyxel.line(x, y + 4, x - 4, y, color)
        pyxel.line(x - 4, y, x, y - 4, color)
        pyxel.pset(x, y, color)
    else:
        pyxel.circb(x, y, 4, color)
        pyxel.circb(x, y, 2, color)


def _station(station: Station, kind: str, tick: int) -> None:
    x, y = station.x, 166
    usable = station.available
    light = EFFECT_COLORS[station.kind] if usable else 5
    edge = 7 if station.flash > 0 else 0
    pyxel.rect(x - 11, y - 3, 23, 4, edge)
    pyxel.rect(x - 9, y - 2, 19, 2, 5)
    # Cada entorno usa una carcasa distinta para sus dispositivos.
    if kind in ("dojo", "festival"):
        pyxel.rect(x - 7, y - 23, 15, 20, edge)
        pyxel.rect(x - 5, y - 21, 11, 16, 4 if kind == "dojo" else 8)
        pyxel.rect(x - 8, y - 24, 17, 3, 1)
        pyxel.rect(x - 8, y - 6, 17, 3, 1)
    elif kind in ("street", "rooftop"):
        pyxel.rect(x - 9, y - 24, 19, 21, edge)
        pyxel.rect(x - 7, y - 22, 15, 17, 5)
        pyxel.rect(x - 6, y - 21, 13, 12, 1)
        pyxel.pset(x + 5, y - 6, light)
    elif kind == "industrial":
        pyxel.rect(x - 3, y - 30, 7, 9, 1)
        pyxel.rect(x - 10, y - 23, 21, 20, edge)
        pyxel.rect(x - 8, y - 21, 17, 16, 4)
        pyxel.rect(x - 6, y - 20, 13, 13, 1)
    elif kind == "coast":
        pyxel.rect(x - 2, y - 27, 5, 6, 1)
        pyxel.tri(x - 10, y - 4, x, y - 25, x + 10, y - 4, edge)
        pyxel.rect(x - 7, y - 15, 15, 10, 4)
    elif kind == "forest":
        pyxel.circ(x, y - 14, 11, edge)
        pyxel.circ(x, y - 14, 9, 3)
        pyxel.rect(x - 7, y - 6, 15, 3, 4)
    else:
        pyxel.rect(x - 10, y - 22, 21, 19, edge)
        pyxel.rect(x - 8, y - 20, 17, 15, 4)
        pyxel.rect(x - 6, y - 19, 13, 13, 1)
    _icon(x, y - 14, station.kind, light)
    if usable and (tick // 12 + x) % 4 == 0:
        pyxel.pset(x - 8, y - 25, light)
    for i in range(station.uses):
        pyxel.pset(x - 3 + i * 3, y - 1, light if usable else 5)


def _drop(arena: ArenaState, tick: int) -> None:
    drop = arena.drop
    if drop is None or drop.y < 29:
        return
    x, y = int(drop.x), int(drop.y)
    color = EFFECT_COLORS[drop.kind]
    for i in range(3):
        pyxel.pset(x + ((tick // 3 + i * 5) % 9) - 4, y - 9 - i * 4, color)
    pyxel.circ(x, y, 8, 0)
    pyxel.circb(x, y, 7, color)
    pyxel.circ(x, y, 5, 1)
    _icon(x, y, drop.kind, color)
    pyxel.pset(x - 6, y - 5, 7)
    for i in range(drop.charges):
        pyxel.pset(x - 2 + i * 4, y + 9, color)
    if y >= 150:
        pyxel.line(x - 8, 166, x + 8, 166, color)


def draw_arena_objects(arena: ArenaState) -> None:
    tick = pyxel.frame_count
    for station in arena.stations:
        _station(station, arena.stage_kind, tick)
    _drop(arena, tick)


def draw_arena_effects(arena: ArenaState, fighters: list[Fighter], bindings) -> None:
    tick = pyxel.frame_count
    for pulse in arena.pulses:
        x, y = int(pulse.x), int(pulse.y)
        direction = 1 if pulse.velocity > 0 else -1
        pyxel.line(x - direction * 11, y, x, y, 12)
        pyxel.circ(x, y, 4, 6)
        pyxel.circ(x + direction, y - 1, 2, 7)
        pyxel.pset(x - direction * 7, y - 3, 12)
    for fighter in fighters:
        if fighter.combat.attack_boosted:
            x, y = int(fighter.x), int(fighter.foot_y)
            pyxel.pset(x - 10 + tick % 7, y - 26, 10)
            pyxel.pset(x + 9 - tick % 5, y - 15, 7)
        station = arena.nearest_station(fighter.x)
        if station and fighter.movement.on_ground and fighter.health.current > 0:
            label = bindings.label(fighter.player, "interact")
            hint = f"[{label}] {EFFECT_LABELS[station.kind]}"
            x = max(2, min(382 - len(hint) * 4, int(fighter.x) - len(hint) * 2))
            y = max(36, int(fighter.foot_y) - 64)
            if fighter.player == 1 and abs(fighters[0].x - fighter.x) < 85:
                y -= 10
            pyxel.rect(x - 2, y - 2, len(hint) * 4 + 4, 10, 0)
            pyxel.text(x, y, hint, EFFECT_COLORS[station.kind])
    for notice in arena.notices:
        x = max(2, min(330, int(notice.x) - 18))
        y = max(36, int(notice.y - notice.age // 5))
        text = EFFECT_LABELS[notice.kind]
        pyxel.rect(x - 2, y - 2, len(text) * 4 + 4, 9, 0)
        pyxel.text(x, y, text, EFFECT_COLORS[notice.kind])
    for fighter in fighters:
        buff = fighter.buffs
        if not (buff.power_charges or buff.speed_timer):
            continue
        x = 12 if fighter.player == 0 else 229
        labels = []
        if buff.power_charges:
            labels.append(f"POT x{buff.power_charges}")
        if buff.speed_timer:
            labels.append(f"VEL {(buff.speed_timer + 59) // 60}s")
        label = "  ".join(labels)
        pyxel.rect(x - 2, 30, len(label) * 4 + 4, 9, 0)
        pyxel.text(x, 32, label, 10 if buff.power_charges else 12)
