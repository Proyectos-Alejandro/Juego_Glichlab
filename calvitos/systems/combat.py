"""Ataques, especiales, pasivas y proyectiles."""

from ..components import Fighter
from .collision import apply_hit, melee_connects, projectile_connects, special_connects


def _start_attack(fighter: Fighter, defender: Fighter, kind: int) -> None:
    combat = fighter.combat
    spec = fighter.spec
    combat.attack_kind = kind
    combat.attack_timer = 1
    combat.attack_has_hit = False
    combat.attack_hits = 0
    if kind == 1:
        combat.attack_cooldown = max(10, int(16 * 1.65 / spec.speed))
        return
    if kind == 2:
        combat.attack_cooldown = max(15, int(25 * 1.65 / spec.speed))
        return

    combat.attack_cooldown = spec.special_cooldown
    special = spec.special_kind
    if special == "counter":
        combat.counter_timer = 48
        combat.attack_timer = 0
        combat.attack_kind = 0
        return
    if special == "heal_burst":
        fighter.health.current = min(fighter.health.maximum, fighter.health.current + 16)
    elif special == "teleport":
        fighter.x = defender.x - fighter.facing * 28.0
        if fighter.x < 25.0:
            fighter.x = 25.0
        elif fighter.x > 359.0:
            fighter.x = 359.0
    elif special in ("wave", "bolt"):
        projectile = combat.projectile
        projectile.active = True
        projectile.x = fighter.x + fighter.facing * 22.0
        projectile.y = fighter.foot_y - 31.0
        projectile.velocity_x = fighter.facing * spec.special_speed
        projectile.life = spec.special_life
        projectile.damage = spec.special_damage
        if spec.ability_kind == "charged_shot":
            projectile.damage += 3
            projectile.velocity_x *= 1.15
            projectile.life += 8
        projectile.color = spec.trim_color


def _update_projectile(attacker: Fighter, defender: Fighter) -> None:
    projectile = attacker.combat.projectile
    if not projectile.active:
        return
    projectile.x += projectile.velocity_x
    projectile.life -= 1
    if projectile.life <= 0 or projectile.x < 8.0 or projectile.x > 376.0:
        projectile.active = False
        return
    if projectile_connects(projectile, defender):
        apply_hit(attacker, defender, projectile.damage, 1.3)
        projectile.active = False


def _update_dash(attacker: Fighter, defender: Fighter) -> None:
    distance = (defender.x - attacker.x) * attacker.facing
    if distance > 20.0:
        step = min(attacker.spec.special_speed, distance - 20.0)
        attacker.x += attacker.facing * step
        if attacker.x < 25.0:
            attacker.x = 25.0
        elif attacker.x > 359.0:
            attacker.x = 359.0


def _update_special(attacker: Fighter, defender: Fighter) -> None:
    combat = attacker.combat
    spec = attacker.spec
    frame = combat.attack_timer

    if spec.special_kind == "dash" and frame <= 5:
        _update_dash(attacker, defender)

    if spec.special_kind == "flurry":
        if frame in (4, 8, 12) and combat.attack_hits < 3:
            if special_connects(attacker, defender):
                apply_hit(attacker, defender, max(1, spec.special_damage // 3), 0.75)
            combat.attack_hits += 1
        return

    if combat.attack_has_hit:
        return
    if spec.special_kind == "dash":
        active_frame = 5
    elif spec.special_kind == "quake":
        active_frame = 7
    elif spec.special_kind == "teleport":
        active_frame = 4
    else:
        active_frame = 6
    if frame >= active_frame:
        if spec.special_kind not in ("wave", "bolt"):
            grounded_only = spec.special_kind == "quake"
            if special_connects(attacker, defender, grounded_only):
                apply_hit(attacker, defender, spec.special_damage, 2.2)
        combat.attack_has_hit = True


def _update_passive(fighter: Fighter) -> None:
    combat = fighter.combat
    if fighter.spec.ability_kind in ("regenerate", "toughness_regen") and fighter.health.current < fighter.health.maximum:
        combat.passive_timer += 1
        if combat.passive_timer >= 300:
            fighter.health.current = min(fighter.health.maximum, fighter.health.current + 1)
            combat.passive_timer = 0
    elif fighter.health.current >= fighter.health.maximum:
        combat.passive_timer = 0


def update_combat(fighters: list[Fighter]) -> None:
    for attacker_index in range(2):
        attacker = fighters[attacker_index]
        defender = fighters[1 - attacker_index]
        combat = attacker.combat
        _update_passive(attacker)

        if combat.attack_cooldown > 0:
            cooldown_step = 2 if attacker.spec.ability_kind == "quick_recovery" else 1
            combat.attack_cooldown = max(0, combat.attack_cooldown - cooldown_step)
        if combat.hurt_timer > 0:
            combat.hurt_timer -= 1
        if combat.counter_timer > 0:
            combat.counter_timer -= 1

        if combat.attack_timer > 0:
            if combat.attack_kind == 1 and not combat.attack_has_hit and combat.attack_timer >= 4:
                if melee_connects(attacker, defender, 1):
                    apply_hit(attacker, defender, attacker.spec.punch_damage, 1.55)
                combat.attack_has_hit = True
            elif combat.attack_kind == 2 and not combat.attack_has_hit and combat.attack_timer >= 7:
                if melee_connects(attacker, defender, 2):
                    apply_hit(attacker, defender, attacker.spec.kick_damage, 2.0)
                combat.attack_has_hit = True
            elif combat.attack_kind == 3:
                _update_special(attacker, defender)

            combat.attack_timer += 1
            if combat.attack_kind == 1:
                duration = 11
            elif combat.attack_kind == 2:
                duration = 17
            elif attacker.spec.special_kind == "flurry":
                duration = 17
            else:
                duration = 21
            if combat.attack_timer > duration:
                combat.attack_timer = 0
                combat.attack_kind = 0

        if combat.attack_timer == 0 and combat.attack_cooldown == 0:
            if attacker.health.current > 0 and combat.hurt_timer == 0:
                if attacker.intent.special_pressed:
                    _start_attack(attacker, defender, 3)
                elif attacker.intent.kick_pressed:
                    _start_attack(attacker, defender, 2)
                elif attacker.intent.punch_pressed:
                    _start_attack(attacker, defender, 1)

        _update_projectile(attacker, defender)


__all__ = ["update_combat"]
