"""Carga de hojas y selección de poses para los luchadores de Pyxel."""

from collections import OrderedDict
from pathlib import Path

import pyxel

from .components import FighterState

SPRITE_DIR = Path(__file__).resolve().parent / "assets" / "sprites"
CELL = 64
ANCHOR_X = 32
ANCHOR_Y = 61
FRAMES = {
    # Hoja clásica de 16 poses, conservada para Tung Tung Sahur.
    "idle_0": 0, "idle_1": 1,
    "walk_0": 2, "walk_1": 3, "walk_2": 4, "walk_3": 5,
    "jump": 6, "crouch": 7, "guard": 8, "punch_wind": 9,
    "punch_hit": 10, "kick": 11, "special_wind": 12,
    "special_hit": 13, "hit": 14, "ko": 15,
}
MODERN_FRAMES = {
    "idle_0": 0, "idle_1": 1,
    "walk_0": 2, "walk_1": 3, "walk_2": 4, "walk_3": 5,
    "jump": 6, "crouch": 7, "guard": 8,
    "punch_wind": 9, "punch_mid": 10, "punch_hit": 11,
    "kick_wind": 12, "kick_mid": 13, "kick_hit": 14, "ko": 15,
}
_banks: OrderedDict[str, int] = OrderedDict()


def sprite_bank(fighter_id: str) -> int:
    """Reutiliza los tres bancos de Pyxel para los luchadores visibles."""
    if fighter_id in _banks:
        _banks.move_to_end(fighter_id)
        return _banks[fighter_id]
    if len(_banks) < 3:
        bank = next(index for index in range(3) if index not in _banks.values())
    else:
        _, bank = _banks.popitem(last=False)
    pyxel.images[bank].load(0, 0, str(SPRITE_DIR / f"{fighter_id}.png"))
    _banks[fighter_id] = bank
    return bank


def pose_index(
    state: FighterState,
    frame: int,
    attack_kind: int,
    attack_timer: int,
    backwards: bool,
    fighter_id: str | None = None,
) -> int:
    modern = fighter_id is not None and fighter_id != "tung_tung_sahur"
    frames = MODERN_FRAMES if modern else FRAMES
    if state == FighterState.IDLE:
        return frames[f"idle_{(frame // 12) % 2}"]
    if state == FighterState.WALK:
        step = (frame // 3) % 4
        return frames[f"walk_{(-step if backwards else step) % 4}"]
    if state == FighterState.ATTACK:
        if modern:
            if attack_kind == 2:
                if attack_timer < 5:
                    return frames["kick_wind"]
                if attack_timer < 9:
                    return frames["kick_mid"]
                if attack_timer < 13:
                    return frames["kick_hit"]
                if attack_timer < 18:
                    return frames["kick_mid"]
                return frames["idle_1"]
            if attack_kind == 3:
                if attack_timer < 6:
                    return frames["punch_wind"]
                if attack_timer < 10:
                    return frames["punch_mid"]
                return frames["punch_hit"]
            if attack_timer < 5:
                return frames["punch_wind"]
            if attack_timer < 8:
                return frames["punch_mid"]
            if attack_timer < 12:
                return frames["punch_hit"]
            if attack_timer < 16:
                return frames["punch_mid"]
            return frames["idle_1"]
        if attack_kind == 2:
            if attack_timer < 5:
                return frames["jump"]
            if attack_timer < 13:
                return frames["kick"]
            return frames["idle_1"]
        if attack_kind == 3:
            return frames["special_wind" if attack_timer < 6 else "special_hit"]
        if attack_timer < 6:
            return frames["punch_wind"]
        if attack_timer < 12:
            return frames["punch_hit"]
        return frames["punch_wind"]
    if modern:
        return frames[{
            FighterState.JUMP: "jump", FighterState.CROUCH: "crouch", FighterState.GUARD: "guard",
            FighterState.HIT: "guard", FighterState.KO: "ko",
        }[state]]
    return FRAMES[{
        FighterState.JUMP: "jump", FighterState.CROUCH: "crouch", FighterState.GUARD: "guard",
        FighterState.HIT: "hit", FighterState.KO: "ko",
    }[state]]


def draw_shadow(center_x: int, floor_y: int, radius: int = 13) -> None:
    pyxel.line(center_x - radius + 3, floor_y, center_x + radius - 3, floor_y, 1)
    pyxel.line(center_x - radius, floor_y + 1, center_x + radius, floor_y + 1, 1)
    pyxel.line(center_x - radius + 3, floor_y + 2, center_x + radius - 3, floor_y + 2, 1)


def draw_fighter_pose(
    spec, center_x: int, foot_y: int, facing: int, state: FighterState,
    frame: int = 0, attack_kind: int = 0, attack_timer: int = 0,
    backwards: bool = False, shadow: bool = True,
) -> None:
    if shadow:
        draw_shadow(center_x, foot_y)
    index = pose_index(state, frame, attack_kind, attack_timer, backwards, spec.id)
    bank = sprite_bank(spec.id)
    pyxel.blt(
        center_x - ANCHOR_X, foot_y - ANCHOR_Y, bank,
        (index % 4) * CELL, (index // 4) * CELL,
        CELL if facing > 0 else -CELL, CELL, 0,
    )
