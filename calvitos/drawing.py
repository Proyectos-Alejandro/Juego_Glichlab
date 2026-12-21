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
    if stage.kind == "dojo":
        # Madera en capas, paneles shoji, vigas y faroles.
        pyxel.rect(0, 0, SCREEN_W, 152, stage.wall)
        for row in range(3):
            for col in range(7):
                tile_x = 13 + col * 52
                tile_y = 28 + row * 37
                pyxel.rect(tile_x, tile_y, 41, 28, 4)
                pyxel.rectb(tile_x, tile_y, 41, 28, 1)
                pyxel.line(tile_x + 20, tile_y + 1, tile_x + 20, tile_y + 27, 7)
                pyxel.line(tile_x + 1, tile_y + 13, tile_x + 40, tile_y + 13, 7)
        pyxel.rect(0, 17, SCREEN_W, 5, 1)
        pyxel.rect(0, 147, SCREEN_W, 5, 1)
        pyxel.rect(74, 19, 236, 12, 0)
        pyxel.rect(79, 20, 226, 7, 4)
        pyxel.rect(88, 34, 208, 43, 1)
        pyxel.rectb(88, 34, 208, 43, 10)
        pyxel.text(124, 51, "DOJO TRADICIONAL", 10)
        for lantern_x in (48, 335):
            pyxel.rect(lantern_x, 38, 2, 25, 0)
            pyxel.rect(lantern_x - 8, 62, 18, 22, 0)
            pyxel.rect(lantern_x - 6, 64, 14, 17, stage.light)
            pyxel.rect(lantern_x - 2, 67, 6, 11, 7)
        for crowd_index in range(8):
            crowd_x = 98 + crowd_index * 25
            crowd_color = 12 if crowd_index % 2 == 0 else 9
            pyxel.circ(crowd_x, 127, 4, crowd_color)
            pyxel.rect(crowd_x - 5, 132, 10, 11, crowd_color)
    elif stage.kind == "street":
        # Siluetas de edificios, ventanas profundas, cartel de neon y lluvia.
        pyxel.rect(0, 0, SCREEN_W, 150, 1)
        pyxel.rect(0, 92, 83, 62, 5)
        pyxel.rect(87, 52, 94, 103, 0)
        pyxel.rect(186, 78, 72, 77, 5)
        pyxel.rect(263, 38, 116, 117, 0)
        for row in range(4):
            for col in range(4):
                window_x = 98 + col * 19
                window_y = 63 + row * 20
                pyxel.rect(window_x, window_y, 9, 10, stage.light if (row + col) % 3 else 12)
        for window_x in (274, 302, 330, 358):
            pyxel.rect(window_x, 54, 11, 13, 12)
            pyxel.rect(window_x, 79, 11, 13, stage.light)
        pyxel.rect(202, 49, 45, 26, 0)
        pyxel.rectb(202, 49, 45, 26, 12)
        pyxel.text(209, 58, "OPEN", 12)
        pyxel.rect(0, 141, SCREEN_W, 11, 0)
        pyxel.line(34, 150, 101, 150, 12)
        pyxel.line(246, 147, 334, 147, 9)
        for rain_index in range(11):
            rain_x = (rain_index * 37 + pyxel.frame_count // 3) % SCREEN_W
            rain_y = 20 + (rain_index * 19) % 117
            pyxel.line(rain_x, rain_y, rain_x - 2, rain_y + 7, 5)
    elif stage.kind == "market":
        # Puestos escalonados, toldos a rayas, cajas y guirnaldas.
        pyxel.rect(0, 0, SCREEN_W, 152, 4)
        pyxel.rect(0, 105, SCREEN_W, 47, 1)
        pyxel.rect(13, 57, 107, 89, 0)
        pyxel.rect(17, 61, 99, 24, 9)
        pyxel.rect(21, 65, 20, 16, 10)
        pyxel.rect(47, 65, 20, 16, 8)
        pyxel.rect(73, 65, 20, 16, 10)
        pyxel.rect(99, 65, 13, 16, 8)
        pyxel.rect(13, 84, 107, 4, 4)
        pyxel.rect(265, 50, 105, 97, 0)
        pyxel.rect(269, 54, 97, 25, 12)
        pyxel.rect(273, 58, 19, 17, 7)
        pyxel.rect(297, 58, 19, 17, 12)
        pyxel.rect(321, 58, 19, 17, 7)
        pyxel.rect(345, 58, 17, 17, 12)
        pyxel.rect(158, 49, 69, 100, 5)
        pyxel.rect(161, 52, 63, 24, 10)
        pyxel.rectb(161, 52, 63, 24, 0)
        pyxel.text(168, 61, "MERCADO", 0)
        for lamp_index in range(7):
            lamp_x = 28 + lamp_index * 53
            pyxel.line(lamp_x, 18, lamp_x, 38, 0)
            pyxel.circ(lamp_x, 41, 5, stage.light if lamp_index % 2 else 10)
            pyxel.circ(lamp_x, 41, 2, 7)
    elif stage.kind == "industrial":
        # Calderas al fondo, entramado de acero, tuberias y luces de alarma.
        pyxel.rect(0, 0, SCREEN_W, 152, 5)
        pyxel.rect(0, 110, SCREEN_W, 42, 0)
        pyxel.rect(22, 43, 55, 109, 1)
        pyxel.rect(34, 17, 27, 28, 5)
        pyxel.rect(38, 7, 19, 12, 0)
        pyxel.rect(291, 35, 65, 117, 1)
        pyxel.rect(307, 10, 31, 29, 5)
        pyxel.rect(314, 0, 18, 13, 0)
        pyxel.rect(86, 74, 204, 78, 0)
        pyxel.rectb(86, 74, 204, 78, 7)
        for beam_x in (93, 142, 191, 240, 283):
            pyxel.rect(beam_x, 78, 4, 70, 5)
        for pipe_y in (82, 101, 120, 139):
            pyxel.rect(92, pipe_y, 192, 3, 5)
        for alarm_x in (110, 269):
            pyxel.rect(alarm_x, 57, 12, 10, 0)
            pyxel.circ(alarm_x + 6, 58, 4, stage.light)
        pyxel.rect(0, 145, SCREEN_W, 7, 5)
    elif stage.kind == "coast":
        # Bandas del atardecer, sol bajo, linea de costa y reflejos.
        pyxel.rect(0, 0, SCREEN_W, 34, 8)
        pyxel.rect(0, 34, SCREEN_W, 31, 9)
        pyxel.rect(0, 65, SCREEN_W, 34, 4)
        pyxel.rect(0, 99, SCREEN_W, 53, 1)
        pyxel.circ(300, 58, 22, 10)
        pyxel.circ(300, 58, 17, 9)
        pyxel.rect(0, 112, SCREEN_W, 6, 5)
        pyxel.rect(0, 121, SCREEN_W, 3, 12)
        pyxel.rect(0, 132, SCREEN_W, 2, 7)
        pyxel.rect(0, 141, SCREEN_W, 4, 12)
        for wave_index in range(8):
            wave_x = 12 + wave_index * 47
            pyxel.line(wave_x, 108 + wave_index % 3 * 8, wave_x + 28, 108 + wave_index % 3 * 8, 7)
        pyxel.rect(27, 83, 4, 69, 0)
        pyxel.rect(30, 91, 66, 5, 4)
        pyxel.rect(30, 100, 52, 4, 4)
        pyxel.rect(0, 149, SCREEN_W, 3, 5)
    elif stage.kind == "rooftop":
        # Cielo de tormenta, torres distantes, antenas, charcos y gotas.
        pyxel.rect(0, 0, SCREEN_W, 152, 1)
        pyxel.rect(0, 84, 48, 68, 5)
        pyxel.rect(53, 51, 57, 101, 0)
        pyxel.rect(116, 72, 52, 80, 5)
        pyxel.rect(173, 39, 67, 113, 0)
        pyxel.rect(246, 66, 54, 86, 5)
        pyxel.rect(305, 46, 79, 106, 0)
        for row in range(3):
            for col in range(3):
                pyxel.rect(181 + col * 18, 50 + row * 20, 8, 9, 10 if (row + col) % 2 else 12)
        pyxel.rect(68, 28, 3, 23, 7)
        pyxel.rect(62, 26, 15, 3, 12)
        pyxel.rect(326, 23, 3, 23, 7)
        pyxel.rect(319, 20, 17, 4, 9)
        pyxel.rect(0, 145, SCREEN_W, 7, 5)
        for rain_index in range(8):
            rain_x = (rain_index * 53 + pyxel.frame_count // 4) % SCREEN_W
            pyxel.line(rain_x, 17 + rain_index % 4 * 19, rain_x - 3, 24 + rain_index % 4 * 19, 5)
    elif stage.kind == "festival":
        # Puerta del santuario, banderines y faroles a diferentes alturas.
        pyxel.rect(0, 0, SCREEN_W, 152, 1)
        pyxel.rect(0, 123, SCREEN_W, 29, 4)
        pyxel.rect(52, 62, 280, 12, 8)
        pyxel.rect(68, 74, 18, 71, 8)
        pyxel.rect(298, 74, 18, 71, 8)
        pyxel.rect(43, 56, 298, 7, 9)
        pyxel.rect(58, 49, 268, 5, 10)
        pyxel.rect(120, 76, 144, 67, 3)
        pyxel.rectb(120, 76, 144, 67, 9)
        pyxel.text(154, 95, "NATSUMATSURI", 10)
        for lamp_index in range(9):
            lamp_x = 27 + lamp_index * 41
            lamp_y = 27 + (lamp_index % 2) * 8
            pyxel.line(lamp_x, 12, lamp_x, lamp_y, 7)
            pyxel.rect(lamp_x - 6, lamp_y, 13, 21, 0)
            pyxel.rect(lamp_x - 4, lamp_y + 2, 9, 16, 8 if lamp_index % 2 else stage.light)
            pyxel.rect(lamp_x - 2, lamp_y + 6, 5, 2, 7)
    else:
        # Bosque en tres planos, troncos, luna filtrada y bruma baja.
        pyxel.rect(0, 0, SCREEN_W, 152, 1)
        pyxel.circ(304, 36, 18, 7)
        pyxel.circ(309, 32, 18, 1)
        pyxel.rect(0, 91, SCREEN_W, 61, 3)
        for tree_x in (9, 53, 99, 282, 329, 371):
            tree_height = 54 + tree_x % 3 * 12
            pyxel.rect(tree_x, 149 - tree_height, 11, tree_height, 4)
            pyxel.rect(tree_x - 15, 93 - tree_x % 3 * 5, 42, 24, 3)
            pyxel.rect(tree_x - 11, 77 - tree_x % 3 * 4, 34, 22, 3)
        pyxel.rect(119, 83, 146, 66, 5)
        pyxel.rect(128, 69, 128, 18, 4)
        pyxel.rect(136, 88, 112, 57, 1)
        pyxel.rectb(136, 88, 112, 57, 10)
        pyxel.text(158, 108, "DOJO DE LA COLINA", 7)
        pyxel.rect(0, 142, SCREEN_W, 10, 7)
        pyxel.rect(0, 147, SCREEN_W, 5, 5)

    # La zona jugable es una plataforma continua; sus juntas quedan bajo los sprites.
    pyxel.rect(0, 152, SCREEN_W, 16, stage.wall)
    pyxel.rect(0, 168, SCREEN_W, SCREEN_H - 168, stage.floor)
    pyxel.rect(0, 168, SCREEN_W, 2, stage.accent)
    if stage.kind in ("dojo", "festival", "forest"):
        for tile_x in range(0, SCREEN_W, 48):
            pyxel.line(tile_x, 170, tile_x, SCREEN_H, 1)
        pyxel.line(0, 195, SCREEN_W, 195, 1)
        pyxel.line(0, 216, SCREEN_W, 216, 1)
    elif stage.kind in ("street", "rooftop"):
        pyxel.rect(0, 187, SCREEN_W, 1, 1)
        for shine_x in (34, 86, 144, 228, 281, 344):
            pyxel.rect(shine_x, 177 + shine_x % 3 * 8, 25, 2, stage.light)
        pyxel.line(0, 216, SCREEN_W, 216, 1)
    elif stage.kind == "industrial":
        for plate_x in range(0, SCREEN_W, 64):
            pyxel.rect(plate_x, 168, 2, 56, 1)
            pyxel.circ(plate_x + 8, 179, 1, 7)
            pyxel.circ(plate_x + 8, 212, 1, 7)
        pyxel.rect(0, 195, SCREEN_W, 2, 1)
    elif stage.kind == "coast":
        pyxel.rect(0, 183, SCREEN_W, 2, 4)
        pyxel.rect(0, 210, SCREEN_W, 2, 4)
        for plank_x in range(16, SCREEN_W, 48):
            pyxel.rect(plank_x, 170, 2, 54, 4)
    else:
        for tile_x in range(0, SCREEN_W, 48):
            pyxel.rect(tile_x, 168, 1, 56, 1)
        pyxel.rect(0, 196, SCREEN_W, 1, 1)


def draw_stage_preview(stage_index: int, x: int, y: int, width: int, height: int) -> None:
    """Miniatura pixelada de un mapa para la galería de selección."""
    stage = STAGES[stage_index]
    horizon = y + height * 3 // 4
    center_x = x + width // 2
    pyxel.rect(x, y, width, height, stage.sky)
    pyxel.rect(x, horizon, width, height - (horizon - y), stage.floor)
    if stage.kind == "dojo":
        pyxel.rect(x + width // 5, y + height // 4, width * 3 // 5, height // 2, stage.wall)
        pyxel.rect(x + width // 4, y + height // 3, width // 2, height // 3, 4)
        pyxel.rect(center_x - width // 8, y + height // 3, width // 4, height // 4, 1)
        pyxel.circ(x + width // 8, y + height // 3, max(2, height // 10), stage.light)
        pyxel.circ(x + width * 7 // 8, y + height // 3, max(2, height // 10), stage.light)
    elif stage.kind == "street":
        pyxel.rect(x, y + height // 3, width // 4, height // 2, 5)
        pyxel.rect(x + width // 3, y + height // 5, width // 4, height * 3 // 5, 0)
        pyxel.rect(x + width * 2 // 3, y + height // 6, width // 3, height * 7 // 10, 1)
        pyxel.rect(x + width // 2, y + height // 3, width // 8, 2, 12)
        pyxel.rect(x + width // 3, horizon - 2, width // 2, 2, stage.light)
    elif stage.kind == "market":
        pyxel.rect(x + width // 8, y + height // 3, width // 3, height // 2, 0)
        pyxel.rect(x + width // 2, y + height // 4, width * 3 // 8, height * 3 // 5, 4)
        pyxel.rect(x + width // 8, y + height // 3, width // 3, max(3, height // 6), 9)
        pyxel.rect(x + width // 2, y + height // 4, width * 3 // 8, max(3, height // 6), 12)
        pyxel.circ(center_x, y + height // 5, max(2, height // 12), 10)
    elif stage.kind == "industrial":
        pyxel.rect(x + width // 8, y + height // 3, width // 5, height // 2, 1)
        pyxel.rect(x + width // 5, y + height // 5, width // 8, height // 3, 5)
        pyxel.rect(x + width // 2, y + height // 4, width * 3 // 8, height * 3 // 5, 0)
        pyxel.rect(x + width * 3 // 4, y + height // 8, width // 8, height // 2, 5)
        pyxel.circ(x + width * 3 // 4, y + height // 8, max(2, height // 10), stage.light)
    elif stage.kind == "coast":
        pyxel.rect(x, y + height // 2, width, max(2, height // 5), 1)
        pyxel.circ(x + width * 3 // 4, y + height // 3, max(4, height // 5), 10)
        pyxel.rect(x, horizon - 3, width, 2, 12)
        pyxel.rect(x + width // 5, horizon + 3, width // 3, 1, 7)
    elif stage.kind == "rooftop":
        pyxel.rect(x, y + height // 2, width // 4, height // 4, 5)
        pyxel.rect(x + width // 4, y + height // 4, width // 3, height // 2, 0)
        pyxel.rect(x + width * 2 // 3, y + height // 3, width // 3, height // 2, 1)
        pyxel.circ(x + width // 2, y + height // 5, max(2, height // 10), 12)
        pyxel.rect(x + width // 2, horizon - 2, width // 3, 1, stage.light)
    elif stage.kind == "festival":
        pyxel.rect(x + width // 5, y + height // 2, width * 3 // 5, height // 4, 3)
        pyxel.rect(x + width // 6, y + height // 3, width * 2 // 3, 2, 9)
        pyxel.rect(x + width // 4, y + height // 4, width // 2, 2, 10)
        pyxel.circ(x + width // 4, y + height // 3, max(2, height // 12), 8)
        pyxel.circ(x + width * 3 // 4, y + height // 3, max(2, height // 12), stage.light)
    else:
        pyxel.rect(x, y + height // 2, width, height // 4, 3)
        for tree_index in range(4):
            tree_x = x + width * (tree_index * 2 + 1) // 8
            pyxel.rect(tree_x, y + height // 3, max(3, width // 12), height // 2, 4)
            pyxel.circ(tree_x, y + height // 3, max(4, height // 4), 3)
        pyxel.rect(x + width // 3, y + height // 2, width // 3, height // 5, 1)
    pyxel.rectb(x, y, width, height, 7)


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
