"""Interacción con el escenario, orbes y bonificaciones temporales."""

from ..arena import ArenaNotice, ArenaState, EnergyDrop, EnergyPulse
from ..components import Fighter
from .collision import apply_hit, projectile_connects

STATION_COOLDOWN = 180
DROP_LIFETIME = 600
FLOOR_DROP_Y = 157.0


def grant_effect(
    arena: ArenaState, fighter: Fighter, kind: str, from_drop: bool, charges: int | None = None,
) -> None:
    if kind == "power":
        amount = charges if charges is not None else (2 if from_drop else 1)
        fighter.buffs.power_charges = min(2, fighter.buffs.power_charges + amount)
    elif kind == "speed":
        fighter.buffs.speed_timer = max(fighter.buffs.speed_timer, 360 if from_drop else 240)
    elif kind == "heal":
        fighter.health.current = min(fighter.health.maximum, fighter.health.current + (25 if from_drop else 15))
    elif kind == "pulse":
        arena.pulses.append(EnergyPulse(
            fighter.player, fighter.x + fighter.facing * 18, fighter.foot_y - 26,
            fighter.facing * 4.8, 13 if from_drop else 9,
        ))
    else:
        raise ValueError(f"Bonificación desconocida: {kind}")
    arena.notices.append(ArenaNotice(fighter.x, fighter.foot_y - 52, kind))
    arena.events.append(kind)


def _update_pulses(arena: ArenaState, fighters: list[Fighter]) -> None:
    alive = []
    for pulse in arena.pulses:
        pulse.x += pulse.velocity
        pulse.life -= 1
        if pulse.life <= 0 or not 8 <= pulse.x <= 376:
            continue
        attacker, defender = fighters[pulse.owner], fighters[1 - pulse.owner]
        if projectile_connects(pulse, defender):
            direction = 1 if pulse.velocity > 0 else -1
            apply_hit(attacker, defender, pulse.damage, 1.0, direction, boosted=False)
        else:
            alive.append(pulse)
    arena.pulses = alive


def _update_drop(arena: ArenaState, fighters: list[Fighter]) -> None:
    arena.next_drop -= 1
    if arena.next_drop <= 0:
        if arena.drop is None:
            arena.drop_serial += 1
            arena.drop = EnergyDrop(arena.rng.randint(45, 339), "power", arena.drop_serial,
                                    charges=arena.rng.randint(1, 2))
            arena.events.append("drop")
        arena.next_drop = arena.rng.randint(1320, 1680)
    drop = arena.drop
    if drop is None:
        return
    drop.age += 1
    drop.velocity = min(3.0, drop.velocity + 0.12)
    drop.y = min(FLOOR_DROP_Y, drop.y + drop.velocity)
    if drop.age >= DROP_LIFETIME:
        arena.drop = None
        return
    candidates = [
        f for f in fighters if f.health.current > 0 and abs(f.x - drop.x) <= 15
        and abs(f.foot_y - 20 - drop.y) <= 21
    ]
    if candidates:
        winner = min(candidates, key=lambda f: (
            (f.x - drop.x) ** 2 + (f.foot_y - 20 - drop.y) ** 2,
            (f.player - drop.serial) % 2,
        ))
        grant_effect(arena, winner, drop.kind, from_drop=True, charges=drop.charges)
        arena.drop = None


def update_arena(arena: ArenaState, fighters: list[Fighter]) -> None:
    arena.events.clear()
    for fighter in fighters:
        if fighter.buffs.speed_timer > 0:
            fighter.buffs.speed_timer -= 1
    for station in arena.stations:
        station.cooldown = max(0, station.cooldown - 1)
        station.flash = max(0, station.flash - 1)
    for notice in arena.notices:
        notice.age += 1
    arena.notices = [notice for notice in arena.notices if notice.age < 55]
    _update_pulses(arena, fighters)

    for station in arena.stations:
        contenders = [f for f in fighters if f.health.current > 0 and f.movement.on_ground
                      and f.intent.interact_pressed and abs(f.x - station.x) <= 20]
        if station.available and contenders:
            winner = min(contenders, key=lambda f: (abs(f.x - station.x), (f.player - station.uses) % 2))
            station.uses -= 1
            station.cooldown, station.flash = STATION_COOLDOWN, 24
            grant_effect(arena, winner, station.kind, from_drop=False)
    _update_drop(arena, fighters)
