"""Genera una lámina de poses y especiales usando el mismo dibujo del juego.

Uso: python tools/render_sprite_preview.py ruta/preview.png
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import pyxel

from calvitos.components import Fighter, FighterState
from calvitos.content import FIGHTERS
from calvitos.effect_drawing import draw_effects, draw_projectiles
from calvitos.sprites import draw_fighter_pose
from calvitos.systems.animation import update_animation
from calvitos.systems.combat import update_combat
from calvitos.systems.movement import update_movement


def main(path):
    try:
        pyxel.init(640, 640, title="Sprites", headless=True)
    except TypeError:
        pyxel.init(640, 640, title="Sprites")
    pyxel.cls(1)
    poses = (("REPOSO", FighterState.IDLE, 0), ("PASO", FighterState.WALK, 3),
             ("SALTO", FighterState.JUMP, 0), ("BAJA", FighterState.CROUCH, 0),
             ("PATADA", FighterState.ATTACK, 0))
    for column, (label, _, _) in enumerate(poses):
        pyxel.text(84 + column * 74, 8, label, 10)
    pyxel.text(455, 8, "ESPECIAL Y PARTICULAS", 10)

    for row, spec in enumerate(FIGHTERS):
        top = 23 + row * 76
        pyxel.line(0, top, 639, top, 5)
        pyxel.text(4, top + 32, spec.name, 7)
        for column, (_, state, frame) in enumerate(poses):
            left = 80 + column * 74
            pyxel.rect(left + 2, top + 3, 70, 70, 5)
            attack_kind = 2 if state == FighterState.ATTACK else 0
            attack_timer = 10 if attack_kind == 2 else 0
            draw_fighter_pose(spec, left + 37, top + 68, 1, state, frame, attack_kind, attack_timer)
        pyxel.rect(452, top + 3, 185, 70, 5)
        # La simulación conserva las coordenadas del juego y la cámara la coloca en la lámina.
        fighter = Fighter(spec, 0, 130, 166, 1)
        opponent = Fighter(FIGHTERS[0], 1, 260, 166, -1)
        fighter.intent.special_pressed = True
        update_combat([fighter, opponent])
        fighter.intent.special_pressed = False
        for _ in range(8):
            update_movement([fighter, opponent])
            update_combat([fighter, opponent])
        update_animation([fighter, opponent])
        pyxel.camera(130 - 508, 166 - (top + 68))
        draw_effects([fighter], foreground=False)
        draw_fighter_pose(spec, int(fighter.x), int(fighter.foot_y), fighter.facing,
                          fighter.animation.state, fighter.animation.frame,
                          fighter.combat.attack_kind, fighter.combat.attack_timer)
        draw_projectiles([fighter])
        draw_effects([fighter], foreground=True)
        pyxel.camera()
        pyxel.text(552, top + 5, spec.special_name.upper(), 7)
    pyxel.screenshot(str(path), scale=2)


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
