"""Dibujo pixelado directo con primitivas de Pyxel."""

import pyxel

from .components import Fighter, FighterState
from .content import STAGES
from .sprites import draw_fighter_pose, draw_shadow
from .stage_drawing import draw_stage, draw_stage_preview


SCREEN_W = 384
SCREEN_H = 224


def draw_centered(y: int, value: str, color: int = 7) -> None:
    pyxel.text((SCREEN_W - len(value) * 4) // 2, y, value, color)


def draw_panel(x: int, y: int, width: int, height: int, color: int = 1) -> None:
    pyxel.rect(x, y, width, height, 0)
    pyxel.rectb(x, y, width, height, 7)
    pyxel.rect(x + 2, y + 2, width - 4, height - 4, color)


def draw_fighter(fighter: Fighter) -> None:
    height = max(0, 166 - int(fighter.foot_y))
    draw_shadow(int(fighter.x), 167, max(5, 13 - height // 8))
    attack_kind = fighter.combat.attack_kind
    attack_timer = fighter.combat.attack_timer
    advance = 0
    vertical = 0
    if attack_kind == 1 and attack_timer > 0:
        if attack_timer <= 4:
            advance = -2
        elif attack_timer <= 7:
            advance = attack_timer - 4
        elif attack_timer <= 11:
            advance = 4
        elif attack_timer <= 15:
            advance = max(0, 4 - (attack_timer - 11))
    elif attack_kind == 2 and attack_timer > 0:
        if attack_timer <= 4:
            advance, vertical = -2, -1
        elif attack_timer <= 8:
            advance, vertical = 0, -2
        elif attack_timer <= 12:
            advance, vertical = 3, -1
        elif attack_timer <= 17:
            advance = 2
    draw_fighter_pose(
        fighter.spec, int(fighter.x + fighter.facing * advance), int(fighter.foot_y + vertical), fighter.facing,
        fighter.animation.state, fighter.animation.frame, attack_kind, attack_timer,
        backwards=fighter.movement.x_velocity * fighter.facing < 0, shadow=False,
    )


def draw_health_bar(
    x: int,
    y: int,
    width: int,
    health: int,
    maximum: int,
    color: int,
    reverse: bool = False,
) -> None:
    pyxel.rect(x, y, width, 8, 0)
    pyxel.rectb(x, y, width, 8, 7)
    fill = (width - 4) * max(0, health) // max(1, maximum)
    if fill > 0:
        fill_x = x + width - 2 - fill if reverse else x + 2
        pyxel.rect(fill_x, y + 2, fill, 4, color)


def draw_fight_hud(fighters: list[Fighter], round_number: int, wins: list[int], frames_left: int) -> None:
    first = fighters[0]
    second = fighters[1]
    pyxel.rect(0, 0, SCREEN_W, 29, 0)
    pyxel.text(12, 5, first.spec.name, 7)
    pyxel.text(12, 16, first.spec.style.upper(), 6)
    draw_health_bar(12, 22, 143, first.health.current, first.health.maximum, first.spec.trim_color)
    pyxel.text(229, 5, second.spec.name, 7)
    pyxel.text(229, 16, second.spec.style.upper(), 6)
    draw_health_bar(229, 22, 143, second.health.current, second.health.maximum, second.spec.trim_color, True)
    seconds = max(0, frames_left // 60)
    timer_text = f"{seconds:02d}"
    pyxel.rect(168, 3, 48, 24, 1)
    pyxel.rectb(168, 3, 48, 24, 7)
    draw_centered(6, timer_text, 10 if seconds <= 10 else 7)
    pyxel.text(175, 19, f"R{round_number}", 7)
    if wins[0] > 0:
        pyxel.circ(160, 9, 2, 10)
    if wins[1] > 0:
        pyxel.circ(224, 9, 2, 10)


def draw_character_card(spec, x: int, y: int, selected: bool, locked: bool, player_label: str) -> None:
    color = 10 if selected else 5
    pyxel.rect(x, y, 142, 113, 1)
    pyxel.rectb(x, y, 142, 113, color)
    pyxel.rect(x + 2, y + 2, 138, 2, color)
    pyxel.rect(x + 2, y + 109, 138, 2, 5)
    pyxel.text(x + 7, y + 7, player_label, color)
    draw_fighter_pose(spec, x + 71, y + 69, 1, FighterState.IDLE, 0, 0)
    pyxel.text(x + 8, y + 85, spec.name, 7)
    pyxel.text(x + 8, y + 96, spec.style.upper(), spec.trim_color)
    if locked:
        pyxel.rect(x + 105, y + 5, 30, 10, 10)
        pyxel.text(x + 109, y + 7, "LISTO", 0)
