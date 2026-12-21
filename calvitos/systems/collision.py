"""Comprobaciones acotadas para golpes cuerpo a cuerpo y proyectiles."""

from ..components import Fighter


def scaled_damage(damage: int, boosted: bool) -> int:
    return max(1, round(damage * 1.35)) if boosted else damage


def melee_connects(attacker: Fighter, defender: Fighter, kind: int) -> bool:
    distance = (defender.x - attacker.x) * attacker.facing
    vertical_distance = abs(defender.foot_y - attacker.foot_y)
    attack_range = attacker.spec.punch_range if kind == 1 else attacker.spec.kick_range
    return distance >= 0.0 and distance <= attack_range and vertical_distance <= 31.0


def special_connects(attacker: Fighter, defender: Fighter, grounded_only: bool = False) -> bool:
    distance = (defender.x - attacker.x) * attacker.facing
    vertical_distance = abs(defender.foot_y - attacker.foot_y)
    if grounded_only and not defender.movement.on_ground:
        return False
    return (
        distance >= 0.0
        and distance <= attacker.spec.special_range
        and vertical_distance <= 38.0
    )


def projectile_connects(projectile, defender: Fighter) -> bool:
    target_y = defender.foot_y - 20.0
    horizontal_distance = defender.x - projectile.x
    return -15.0 <= horizontal_distance <= 15.0 and abs(target_y - projectile.y) <= 17.0


def apply_hit(
    attacker: Fighter, defender: Fighter, damage: int, push: float,
    push_direction: int | None = None, boosted: bool | None = None,
) -> None:
    direction = attacker.facing if push_direction is None else push_direction
    if defender.health.current <= 0:
        return
    if defender.combat.counter_timer > 0:
        defender.combat.counter_timer = 0
        effect = defender.combat.effect
        effect.duration = min(effect.duration, effect.age + 6)
        attacker.health.current -= scaled_damage(defender.spec.special_damage, defender.combat.attack_boosted)
        defender.combat.attack_boosted = False
        if attacker.health.current < 0:
            attacker.health.current = 0
        attacker.combat.hurt_timer = 18
        attacker.movement.x_velocity = -attacker.facing * 2.8
        attacker.movement.y_velocity = -0.5
        attacker.movement.on_ground = False
        return

    damage = scaled_damage(damage, attacker.combat.attack_boosted if boosted is None else boosted)
    if attacker.spec.ability_kind == "comeback" and attacker.health.current <= attacker.health.maximum * 0.35:
        damage = int(damage * 1.25)
    guarded = (
        defender.intent.guard
        and defender.movement.on_ground
        and defender.facing == -direction
    )
    if guarded:
        if defender.spec.ability_kind == "iron_guard":
            damage = max(1, damage // 7)
            push *= 0.08
        else:
            damage = max(1, damage // 4)
            push *= 0.28
    else:
        if defender.spec.ability_kind == "anchor":
            damage = max(1, int(damage * 0.9))
            push *= 0.3
        else:
            defender.combat.hurt_timer = 12
            if defender.spec.ability_kind in ("toughness", "toughness_regen"):
                damage = max(1, int(damage * 0.8))
            else:
                defender.movement.y_velocity = -0.65
                defender.movement.on_ground = False
        if defender.spec.ability_kind == "light_footed":
            push *= 0.5
    defender.health.current -= damage
    if defender.health.current < 0:
        defender.health.current = 0
    defender.movement.x_velocity = direction * push
