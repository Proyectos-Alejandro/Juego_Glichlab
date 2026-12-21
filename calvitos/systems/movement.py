"""Movimiento horizontal, salto, gravedad y separación de los luchadores."""

from ..components import Fighter


FLOOR_Y = 166.0
LEFT_LIMIT = 25.0
RIGHT_LIMIT = 359.0
GRAVITY = 0.27
JUMP_SPEED = -5.35
MIN_FIGHTER_GAP = 18.0
GROUND_COLLISION_HEIGHT = 32.0


def update_movement(fighters: list[Fighter]) -> None:
    for fighter in fighters:
        movement = fighter.movement
        intent = fighter.intent
        if fighter.health.current <= 0:
            movement.x_velocity = 0.0
        elif intent.horizontal and not (intent.guard and movement.on_ground):
            multiplier = 1.35 if fighter.buffs.speed_timer > 0 else 1.0
            movement.x_velocity = intent.horizontal * movement.speed * multiplier
        else:
            movement.x_velocity *= 0.68
            if -0.18 < movement.x_velocity < 0.18:
                movement.x_velocity = 0.0

        if intent.jump_pressed and movement.jumps_remaining > 0 and fighter.health.current > 0:
            movement.y_velocity = JUMP_SPEED
            movement.on_ground = False
            movement.jumps_remaining -= 1

        if not movement.on_ground:
            movement.y_velocity += GRAVITY
            fighter.foot_y += movement.y_velocity
            if fighter.foot_y >= FLOOR_Y:
                fighter.foot_y = FLOOR_Y
                movement.y_velocity = 0.0
                movement.on_ground = True
                movement.jumps_remaining = 2 if fighter.spec.ability_kind == "double_jump" else 1

        fighter.x += movement.x_velocity
        if fighter.x < LEFT_LIMIT:
            fighter.x = LEFT_LIMIT
        elif fighter.x > RIGHT_LIMIT:
            fighter.x = RIGHT_LIMIT

    first = fighters[0]
    second = fighters[1]
    distance = second.x - first.x
    vertical_distance = abs(second.foot_y - first.foot_y)
    if abs(distance) < MIN_FIGHTER_GAP and vertical_distance <= GROUND_COLLISION_HEIGHT:
        order = 1.0 if distance >= 0.0 else -1.0
        midpoint = (first.x + second.x) * 0.5
        first.x = midpoint - order * MIN_FIGHTER_GAP * 0.5
        second.x = midpoint + order * MIN_FIGHTER_GAP * 0.5
        if order > 0.0:
            if first.x < LEFT_LIMIT:
                first.x = LEFT_LIMIT
                second.x = LEFT_LIMIT + MIN_FIGHTER_GAP
            if second.x > RIGHT_LIMIT:
                second.x = RIGHT_LIMIT
                first.x = RIGHT_LIMIT - MIN_FIGHTER_GAP
        else:
            if second.x < LEFT_LIMIT:
                second.x = LEFT_LIMIT
                first.x = LEFT_LIMIT + MIN_FIGHTER_GAP
            if first.x > RIGHT_LIMIT:
                first.x = RIGHT_LIMIT
                second.x = RIGHT_LIMIT - MIN_FIGHTER_GAP

    if first.x <= second.x:
        first.facing = 1
        second.facing = -1
    else:
        first.facing = -1
        second.facing = 1
