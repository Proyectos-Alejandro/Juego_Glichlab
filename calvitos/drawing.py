"""Dibujo pixelado directo con primitivas de Pyxel."""

import pyxel

from .components import Fighter, FighterState
from .content import STAGES


SCREEN_W = 384
SCREEN_H = 224


def draw_centered(y: int, value: str, color: int = 7) -> None:
    pyxel.text((SCREEN_W - len(value) * 4) // 2, y, value, color)


def draw_panel(x: int, y: int, width: int, height: int, color: int = 1) -> None:
    pyxel.rect(x, y, width, height, 0)
    pyxel.rectb(x, y, width, height, 7)
    pyxel.rect(x + 2, y + 2, width - 4, height - 4, color)


def draw_stage(stage_index: int) -> None:
    stage = STAGES[stage_index]
    pyxel.cls(stage.sky)
    if stage_index == 0:
        # El gimnasio: pared con ventanas, banderines y cuerdas del ring.
        pyxel.rect(0, 0, SCREEN_W, 152, 5)
        pyxel.rect(0, 22, SCREEN_W, 2, 4)
        pyxel.rect(18, 30, 50, 42, 1)
        pyxel.rectb(18, 30, 50, 42, 7)
        pyxel.rect(22, 34, 42, 34, 12)
        pyxel.rect(91, 24, 202, 39, 4)
        pyxel.rectb(91, 24, 202, 39, 7)
        pyxel.text(112, 39, "GIMNASIO DEL BARRIO", 7)
        pyxel.rect(316, 29, 48, 43, 1)
        pyxel.rectb(316, 29, 48, 43, 7)
        pyxel.rect(320, 33, 40, 35, 12)
        pyxel.rect(0, 106, SCREEN_W, 3, 7)
        pyxel.rect(0, 118, SCREEN_W, 2, 8)
        pyxel.rect(0, 132, SCREEN_W, 2, 7)
        pyxel.rect(0, 141, SCREEN_W, 2, 8)
        pyxel.rect(75, 74, 3, 68, 0)
        pyxel.rect(306, 74, 3, 68, 0)
        for crowd_index in range(8):
            crowd_x = 91 + crowd_index * 26
            crowd_color = 12 if crowd_index % 2 == 0 else 9
            pyxel.circ(crowd_x, 92, 4, crowd_color)
            pyxel.rect(crowd_x - 5, 97, 10, 7, crowd_color)
    elif stage_index == 1:
        # El mercado: fachadas pequeñas y toldos de colores planos.
        pyxel.rect(0, 74, SCREEN_W, 78, 4)
        pyxel.rect(8, 48, 96, 95, 5)
        pyxel.rect(8, 48, 96, 10, 9)
        pyxel.rect(12, 72, 39, 45, 1)
        pyxel.rectb(12, 72, 39, 45, 7)
        pyxel.rect(61, 72, 39, 45, 1)
        pyxel.rectb(61, 72, 39, 45, 7)
        pyxel.rect(126, 62, 132, 81, 3)
        pyxel.rect(126, 62, 132, 12, 10)
        pyxel.rect(135, 62, 5, 12, 7)
        pyxel.rect(157, 62, 5, 12, 7)
        pyxel.rect(179, 62, 5, 12, 7)
        pyxel.rect(201, 62, 5, 12, 7)
        pyxel.rect(223, 62, 5, 12, 7)
        pyxel.rect(138, 91, 48, 39, 1)
        pyxel.rectb(138, 91, 48, 39, 7)
        pyxel.rect(196, 91, 48, 39, 1)
        pyxel.rectb(196, 91, 48, 39, 7)
        pyxel.rect(280, 50, 94, 93, 5)
        pyxel.rect(280, 50, 94, 10, 12)
        pyxel.rect(286, 77, 36, 44, 1)
        pyxel.rectb(286, 77, 36, 44, 7)
        pyxel.rect(329, 77, 36, 44, 1)
        pyxel.rectb(329, 77, 36, 44, 7)
        pyxel.rect(0, 138, SCREEN_W, 5, 0)
        pyxel.rect(0, 143, SCREEN_W, 9, 4)
    else:
        # La azotea: skyline, antenas y luna sobre el taller.
        pyxel.circ(321, 34, 13, 10)
        pyxel.circ(316, 30, 13, 1)
        pyxel.rect(0, 69, 46, 83, 5)
        pyxel.rect(50, 49, 54, 103, 1)
        pyxel.rect(108, 80, 46, 72, 5)
        pyxel.rect(158, 57, 72, 95, 1)
        pyxel.rect(234, 83, 51, 69, 5)
        pyxel.rect(290, 62, 94, 90, 1)
        for window_row in range(3):
            window_y = 75 + window_row * 20
            for window_col in range(4):
                window_x = 300 + window_col * 19
                pyxel.rect(window_x, window_y, 8, 8, 10 if (window_row + window_col) % 3 else 12)
        pyxel.rect(67, 37, 2, 12, 7)
        pyxel.rect(66, 34, 5, 4, 10)
        pyxel.rect(191, 44, 3, 13, 7)
        pyxel.rect(187, 42, 11, 3, 12)
        pyxel.rect(0, 145, SCREEN_W, 7, 5)
        pyxel.rect(14, 122, 82, 20, 4)
        pyxel.rectb(14, 122, 82, 20, 7)
        pyxel.text(22, 129, "TALLER", 7)

    pyxel.rect(0, 152, SCREEN_W, 16, stage.wall)
    pyxel.rect(0, 168, SCREEN_W, SCREEN_H - 168, stage.floor)
    pyxel.rect(0, 168, SCREEN_W, 2, stage.accent)
    pyxel.rect(0, 196, SCREEN_W, 1, 1)
    pyxel.rect(0, 220, SCREEN_W, 1, 1)
    pyxel.rect(18, 181, 34, 2, 1)
    pyxel.rect(119, 207, 48, 2, 1)
    pyxel.rect(249, 185, 30, 2, 1)
    pyxel.rect(321, 215, 41, 2, 1)


def _pixel_box(cx: int, facing: int, local_x: int, y: int, width: int, height: int, color: int) -> None:
    x = cx + local_x if facing > 0 else cx - local_x - width
    pyxel.rect(x, y, width, height, color)


def draw_fighter_pose(
    spec,
    center_x: int,
    foot_y: int,
    facing: int,
    state: FighterState,
    frame: int = 0,
    attack_kind: int = 0,
) -> None:
    """Dibuja un sprite grande por capas: silueta, ropa, volumen y rasgos."""
    foot_y = int(foot_y)
    pyxel.circ(center_x, foot_y + 1, 13, 1)
    if state == FighterState.KO:
        _pixel_box(center_x, facing, -24, foot_y - 12, 42, 10, 0)
        _pixel_box(center_x, facing, -21, foot_y - 11, 34, 6, spec.main_color)
        _pixel_box(center_x, facing, 13, foot_y - 16, 13, 13, 0)
        _pixel_box(center_x, facing, 15, foot_y - 14, 9, 9, spec.skin_color)
        return

    crouching = state == FighterState.CROUCH
    jumping = state == FighterState.JUMP
    step = 3 if state == FighterState.WALK and frame % 12 < 6 else -3 if state == FighterState.WALK else 0
    body_top = foot_y - (30 if crouching else 42 if jumping else 38)
    head_top = body_top - (15 if crouching else 18)

    # Piernas amplias con pantalones, rodilleras, botas y reflejos.
    if state == FighterState.ATTACK and attack_kind == 2:
        _pixel_box(center_x, facing, -10, foot_y - 22, 10, 20, 0)
        _pixel_box(center_x, facing, -8, foot_y - 20, 7, 16, spec.trim_color)
        _pixel_box(center_x, facing, 4, foot_y - 19, 25, 10, 0)
        _pixel_box(center_x, facing, 6, foot_y - 17, 22, 6, spec.trim_color)
        _pixel_box(center_x, facing, 24, foot_y - 16, 10, 8, 0)
        _pixel_box(center_x, facing, 26, foot_y - 15, 7, 5, 7)
    elif jumping:
        _pixel_box(center_x, facing, -14, foot_y - 18, 11, 13, 0)
        _pixel_box(center_x, facing, -12, foot_y - 16, 7, 9, spec.trim_color)
        _pixel_box(center_x, facing, 4, foot_y - 22, 11, 14, 0)
        _pixel_box(center_x, facing, 6, foot_y - 20, 7, 10, spec.trim_color)
    else:
        left_top = foot_y - 21 + step
        right_top = foot_y - 21 - step
        if crouching:
            left_top = foot_y - 15 + step
            right_top = foot_y - 15 - step
        _pixel_box(center_x, facing, -12, left_top, 11, foot_y - 3 - left_top, 0)
        _pixel_box(center_x, facing, -10, left_top + 2, 7, foot_y - 7 - left_top, spec.trim_color)
        _pixel_box(center_x, facing, 2, right_top, 11, foot_y - 3 - right_top, 0)
        _pixel_box(center_x, facing, 4, right_top + 2, 7, foot_y - 7 - right_top, spec.trim_color)
    _pixel_box(center_x, facing, -14, foot_y - 6, 14, 6, 0)
    _pixel_box(center_x, facing, -12, foot_y - 5, 10, 3, spec.main_color)
    _pixel_box(center_x, facing, 1, foot_y - 6, 14, 6, 0)
    _pixel_box(center_x, facing, 3, foot_y - 5, 10, 3, spec.main_color)
    _pixel_box(center_x, facing, -12, foot_y - 10, 23, 3, 0)
    _pixel_box(center_x, facing, -10, foot_y - 9, 19, 2, spec.main_color)

    # Torso, cinturón y sombreado lateral para dar volumen al sprite.
    _pixel_box(center_x, facing, -13, body_top, 26, 27, 0)
    _pixel_box(center_x, facing, -10, body_top + 2, 20, 22, spec.main_color)
    _pixel_box(center_x, facing, -10, body_top + 4, 4, 17, 1)
    _pixel_box(center_x, facing, -7, body_top + 5, 3, 9, 7)
    _pixel_box(center_x, facing, -9, body_top + 19, 18, 4, spec.trim_color)
    _pixel_box(center_x, facing, -2, body_top + 18, 5, 6, 7)
    _pixel_box(center_x, facing, -13, body_top + 1, 26, 5, 0)
    _pixel_box(center_x, facing, -11, body_top + 2, 22, 3, spec.main_color)

    # Brazos largos y puños; el frente cambia según la acción.
    if state == FighterState.GUARD:
        _pixel_box(center_x, facing, -17, body_top + 7, 13, 9, 0)
        _pixel_box(center_x, facing, -15, body_top + 8, 10, 6, spec.main_color)
        _pixel_box(center_x, facing, 2, body_top + 4, 15, 9, 0)
        _pixel_box(center_x, facing, 4, body_top + 5, 12, 6, spec.skin_color)
        _pixel_box(center_x, facing, 11, body_top + 5, 7, 6, spec.trim_color)
        _pixel_box(center_x, facing, 0, body_top + 12, 17, 9, 0)
        _pixel_box(center_x, facing, 2, body_top + 13, 13, 6, spec.skin_color)
    elif state == FighterState.ATTACK and attack_kind in (1, 3):
        _pixel_box(center_x, facing, -16, body_top + 8, 11, 10, 0)
        _pixel_box(center_x, facing, -14, body_top + 9, 8, 7, spec.main_color)
        _pixel_box(center_x, facing, 4, body_top + 8, 22, 10, 0)
        _pixel_box(center_x, facing, 6, body_top + 10, 18, 6, spec.skin_color)
        _pixel_box(center_x, facing, 20, body_top + 10, 9, 8, spec.trim_color)
        if attack_kind == 3 and frame % 4 < 2:
            _pixel_box(center_x, facing, 29, body_top + 7, 5, 13, spec.trim_color)
            _pixel_box(center_x, facing, 34, body_top + 10, 4, 7, 7)
    elif state == FighterState.HIT:
        _pixel_box(center_x, facing, -19, body_top + 7, 13, 9, 0)
        _pixel_box(center_x, facing, -17, body_top + 8, 9, 6, spec.skin_color)
        _pixel_box(center_x, facing, 5, body_top + 12, 12, 8, 0)
        _pixel_box(center_x, facing, 7, body_top + 13, 8, 5, spec.main_color)
    else:
        arm_y = body_top + 9 + (2 if state == FighterState.WALK and frame % 8 < 4 else 0)
        _pixel_box(center_x, facing, -17, arm_y, 12, 9, 0)
        _pixel_box(center_x, facing, -15, arm_y + 1, 8, 6, spec.main_color)
        _pixel_box(center_x, facing, 5, body_top + 9, 13, 9, 0)
        _pixel_box(center_x, facing, 7, body_top + 10, 8, 6, spec.skin_color)
        _pixel_box(center_x, facing, 13, body_top + 10, 7, 7, spec.trim_color)

    # Cabeza de perfil, pómulo, nariz, pelo y un detalle propio por personaje.
    if spec.id == "sombra":
        _pixel_box(center_x, facing, -11, head_top - 2, 23, 22, 0)
        _pixel_box(center_x, facing, -8, head_top + 1, 16, 16, spec.main_color)
    else:
        _pixel_box(center_x, facing, -10, head_top, 21, 21, 0)
    _pixel_box(center_x, facing, -7, head_top + 3, 15, 15, spec.skin_color)
    _pixel_box(center_x, facing, 5, head_top + 7, 5, 3, 0)
    _pixel_box(center_x, facing, 8, head_top + 8, 4, 3, spec.skin_color)
    _pixel_box(center_x, facing, 1, head_top + 6, 3, 3, 0)
    _pixel_box(center_x, facing, -2, head_top + 14, 7, 2, 4)

    if spec.id == "calvete":
        _pixel_box(center_x, facing, -8, head_top + 4, 17, 4, spec.trim_color)
        _pixel_box(center_x, facing, -12, head_top + 6, 6, 3, spec.trim_color)
        _pixel_box(center_x, facing, -4, head_top + 1, 7, 2, 7)
    elif spec.id == "calvito":
        _pixel_box(center_x, facing, -8, head_top, 16, 5, spec.main_color)
        _pixel_box(center_x, facing, -7, head_top - 4, 5, 6, spec.trim_color)
        _pixel_box(center_x, facing, 1, head_top - 5, 5, 7, spec.main_color)
        _pixel_box(center_x, facing, 7, head_top - 3, 4, 5, spec.trim_color)
    elif spec.id == "chispa":
        _pixel_box(center_x, facing, -14, head_top + 2, 8, 13, 0)
        _pixel_box(center_x, facing, -18, head_top + 7, 8, 6, spec.hair_color)
        _pixel_box(center_x, facing, -8, head_top + 2, 18, 4, spec.trim_color)
        _pixel_box(center_x, facing, 10, head_top + 1, 5, 5, spec.hair_color)
    elif spec.id == "bigotes":
        _pixel_box(center_x, facing, -9, head_top + 1, 17, 4, spec.hair_color)
        _pixel_box(center_x, facing, 0, head_top + 11, 13, 5, spec.hair_color)
        _pixel_box(center_x, facing, 6, head_top + 13, 8, 3, spec.trim_color)
    elif spec.id == "tornillo":
        _pixel_box(center_x, facing, -11, head_top - 3, 23, 8, 0)
        _pixel_box(center_x, facing, -9, head_top - 1, 18, 4, spec.hair_color)
        _pixel_box(center_x, facing, -2, head_top - 6, 6, 4, spec.trim_color)
    elif spec.id == "sombra":
        _pixel_box(center_x, facing, -8, head_top + 8, 17, 6, spec.trim_color)
        _pixel_box(center_x, facing, 5, head_top + 9, 5, 2, 7)
    elif spec.id == "brava":
        _pixel_box(center_x, facing, -12, head_top + 1, 18, 4, spec.trim_color)
        _pixel_box(center_x, facing, -16, head_top + 4, 6, 13, spec.hair_color)
        _pixel_box(center_x, facing, -18, head_top + 13, 7, 8, spec.trim_color)
    else:
        _pixel_box(center_x, facing, -10, head_top + 1, 19, 4, spec.hair_color)
        _pixel_box(center_x, facing, -11, head_top - 4, 7, 7, spec.trim_color)
        _pixel_box(center_x, facing, -3, head_top - 7, 7, 10, 10)
        _pixel_box(center_x, facing, 5, head_top - 4, 7, 7, spec.trim_color)

    # Brillos y lineas de velocidad con bloques de 1-3 px.
    _pixel_box(center_x, facing, -6, body_top + 7, 2, 3, 7)
    if state == FighterState.ATTACK and frame % 3 == 0:
        _pixel_box(center_x, facing, 31, body_top + 4, 8, 2, 7)
        _pixel_box(center_x, facing, 35, body_top + 21, 6, 2, spec.trim_color)
    if state == FighterState.ATTACK and attack_kind == 3:
        if spec.special_kind == "flurry":
            pyxel.circb(center_x, body_top + 13, 23, spec.trim_color)
        elif spec.special_kind == "quake":
            pyxel.rect(center_x - 30, foot_y - 10, 15, 2, spec.trim_color)
            pyxel.rect(center_x + 15, foot_y - 13, 18, 2, spec.trim_color)
        elif spec.special_kind == "heal_burst":
            pyxel.circb(center_x, body_top + 13, 22, spec.trim_color)
        elif spec.special_kind == "dash":
            pyxel.rect(center_x - facing * 24, body_top + 8, 10, 2, 7)
            pyxel.rect(center_x - facing * 32, body_top + 15, 7, 2, spec.trim_color)
        elif spec.special_kind == "teleport":
            pyxel.rect(center_x - facing * 19, body_top + 10, 8, 15, spec.trim_color)
            pyxel.rect(center_x - facing * 28, body_top + 16, 5, 2, 7)
    elif state == FighterState.GUARD and spec.special_kind == "counter":
        pyxel.circb(center_x + facing * 9, body_top + 14, 24, spec.trim_color)


def draw_fighter(fighter: Fighter) -> None:
    draw_fighter_pose(
        fighter.spec,
        int(fighter.x),
        int(fighter.foot_y),
        fighter.facing,
        fighter.animation.state,
        fighter.animation.frame,
        fighter.combat.attack_kind,
    )


def draw_projectiles(fighters: list[Fighter]) -> None:
    for fighter in fighters:
        projectile = fighter.combat.projectile
        if projectile.active:
            x = int(projectile.x)
            y = int(projectile.y)
            if fighter.spec.special_kind == "bolt":
                pyxel.line(x - 9, y + 3, x - 3, y - 4, projectile.color)
                pyxel.line(x - 3, y - 4, x + 1, y + 3, 7)
                pyxel.line(x + 1, y + 3, x + 7, y - 4, projectile.color)
                pyxel.rect(x - 2, y - 2, 4, 4, 7)
            else:
                pyxel.circ(x, y, 7, projectile.color)
                pyxel.circ(x, y, 3, 7)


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
    pyxel.text(x + 7, y + 7, player_label, color)
    draw_fighter_pose(spec, x + 71, y + 69, 1, FighterState.IDLE, 0, 0)
    pyxel.text(x + 8, y + 85, spec.name, 7)
    pyxel.text(x + 8, y + 96, spec.style.upper(), spec.trim_color)
    if locked:
        pyxel.rect(x + 105, y + 5, 30, 10, 10)
        pyxel.text(x + 109, y + 7, "LISTO", 0)
