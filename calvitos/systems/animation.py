"""Estado visual derivado del movimiento, defensa y combate."""

from ..components import Fighter, FighterState


def update_animation(fighters: list[Fighter]) -> None:
    for fighter in fighters:
        if fighter.health.current <= 0:
            state = FighterState.KO
        elif fighter.combat.hurt_timer > 0:
            state = FighterState.HIT
        elif fighter.combat.attack_timer > 0:
            state = FighterState.ATTACK
        elif (fighter.intent.guard or fighter.combat.counter_timer > 0) and fighter.movement.on_ground:
            state = FighterState.GUARD
        elif not fighter.movement.on_ground:
            state = FighterState.JUMP
        elif fighter.intent.crouch:
            state = FighterState.CROUCH
        elif fighter.movement.x_velocity != 0.0:
            state = FighterState.WALK
        else:
            state = FighterState.IDLE

        animation = fighter.animation
        if animation.state == state:
            animation.frame = 0 if animation.frame >= 23 else animation.frame + 1
        else:
            animation.state = state
            animation.frame = 0
