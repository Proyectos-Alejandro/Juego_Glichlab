"""Trayectorias escalonadas para las caidas de KO."""

import math

from ..components import Fighter, FighterState


KO_RECOIL_FRAMES = 22
KO_FLIGHT_FRAMES = 52
KO_LANDING_FRAMES = 28
KO_ANIMATION_FRAMES = 132
FLOOR_Y = 166.0

_STYLE_MOTION = {
    "champion": (42.0, 31.0, 9.0),
    "rebound": (34.0, 25.0, 18.0),
    "fire": (38.0, 27.0, 11.0),
    "moustache": (30.0, 19.0, 7.0),
    "quake": (23.0, 16.0, 5.0),
    "shadow": (51.0, 35.0, 12.0),
    "heart": (27.0, 18.0, 6.0),
    "lightning": (39.0, 28.0, 13.0),
    "drum": (32.0, 22.0, 8.0),
}


def start_knockout(fighter: Fighter, direction: int) -> None:
    """Captura el punto de impacto y arranca la animacion de caida."""
    sequence = fighter.knockout
    sequence.active = True
    sequence.age = 0
    sequence.start_x = fighter.x
    sequence.start_y = fighter.foot_y
    sequence.direction = 1 if direction >= 0 else -1
    fighter.movement.x_velocity = 0.0
    fighter.movement.y_velocity = 0.0
    fighter.movement.on_ground = False
    fighter.animation.state = FighterState.HIT
    fighter.animation.frame = 0


def update_knockouts(fighters: list[Fighter]) -> None:
    """Anima la reaccion, el vuelo, el rebote y la pose final del KO."""
    for fighter in fighters:
        sequence = fighter.knockout
        if not sequence.active:
            continue

        sequence.age += 1
        age = sequence.age
        lift, travel, bounce = _STYLE_MOTION[fighter.spec.finish_style]

        if age <= KO_RECOIL_FRAMES:
            progress = age / KO_RECOIL_FRAMES
            fighter.x = max(
                25.0,
                min(359.0, sequence.start_x + sequence.direction * progress * 5.0),
            )
            fighter.foot_y = sequence.start_y - math.sin(math.pi * progress) * 6.0
            fighter.animation.state = FighterState.HIT
        elif age <= KO_RECOIL_FRAMES + KO_FLIGHT_FRAMES:
            progress = (age - KO_RECOIL_FRAMES) / KO_FLIGHT_FRAMES
            fighter.x = max(
                25.0,
                min(
                    359.0,
                    sequence.start_x + sequence.direction * (5.0 + travel * progress),
                ),
            )
            base_y = sequence.start_y + (FLOOR_Y - sequence.start_y) * progress
            fighter.foot_y = base_y - math.sin(math.pi * progress) * lift
            fighter.animation.state = FighterState.JUMP if progress < 0.82 else FighterState.HIT
        elif age <= KO_RECOIL_FRAMES + KO_FLIGHT_FRAMES + KO_LANDING_FRAMES:
            progress = (age - KO_RECOIL_FRAMES - KO_FLIGHT_FRAMES) / KO_LANDING_FRAMES
            fighter.x = max(
                25.0,
                min(359.0, sequence.start_x + sequence.direction * (5.0 + travel)),
            )
            fighter.foot_y = FLOOR_Y - math.sin(math.pi * progress) * bounce
            fighter.animation.state = FighterState.HIT if progress < 0.35 else FighterState.KO
        elif fighter.spec.finish_style == "rebound" and age <= 126:
            settle_age = age - KO_RECOIL_FRAMES - KO_FLIGHT_FRAMES - KO_LANDING_FRAMES - 1
            bounce_index = settle_age // 12
            cycle = settle_age % 12
            amplitude = 9.0 if bounce_index == 0 else 4.0
            fighter.x = max(
                25.0,
                min(359.0, sequence.start_x + sequence.direction * (5.0 + travel)),
            )
            fighter.foot_y = FLOOR_Y - math.sin(math.pi * cycle / 12) * amplitude
            fighter.animation.state = FighterState.JUMP if cycle < 6 else FighterState.KO
        else:
            fighter.x = max(
                25.0,
                min(359.0, sequence.start_x + sequence.direction * (5.0 + travel)),
            )
            fighter.foot_y = FLOOR_Y
            fighter.animation.state = FighterState.KO

        fighter.animation.frame = age
        if age >= KO_ANIMATION_FRAMES:
            sequence.age = KO_ANIMATION_FRAMES
            sequence.active = False
