"""Componentes simples que describen el estado mutable de cada luchador."""

from dataclasses import dataclass, field
from enum import Enum, auto

from .content import FighterSpec


class FighterState(Enum):
    IDLE = auto()
    WALK = auto()
    JUMP = auto()
    CROUCH = auto()
    ATTACK = auto()
    GUARD = auto()
    HIT = auto()
    KO = auto()


@dataclass(slots=True)
class InputIntent:
    horizontal: int = 0
    jump_pressed: bool = False
    crouch: bool = False
    guard: bool = False
    punch_pressed: bool = False
    kick_pressed: bool = False
    special_pressed: bool = False
    interact_pressed: bool = False


@dataclass(slots=True)
class MovementComponent:
    speed: float
    x_velocity: float = 0.0
    y_velocity: float = 0.0
    on_ground: bool = True
    jumps_remaining: int = 1


@dataclass(slots=True)
class HealthComponent:
    current: int = 100
    maximum: int = 100


@dataclass(slots=True)
class ProjectileComponent:
    active: bool = False
    x: float = 0.0
    y: float = 0.0
    velocity_x: float = 0.0
    life: int = 0
    damage: int = 0
    color: int = 10
    boosted: bool = False


@dataclass(slots=True)
class BuffComponent:
    power_charges: int = 0
    speed_timer: int = 0


@dataclass(slots=True)
class SpecialEffect:
    """Posición inicial y edad del efecto visual de un especial."""

    x: float = 0.0
    foot_y: float = 0.0
    facing: int = 1
    age: int = 0
    duration: int = 0

    @property
    def active(self) -> bool:
        return self.age < self.duration

    def start(self, fighter: "Fighter", duration: int) -> None:
        self.x, self.foot_y, self.facing = fighter.x, fighter.foot_y, fighter.facing
        self.age, self.duration = 0, duration

    def advance(self) -> None:
        if self.active:
            self.age += 1

    def clear(self) -> None:
        self.age = self.duration = 0


@dataclass(slots=True)
class CombatComponent:
    attack_kind: int = 0  # 0 ninguno, 1 puño, 2 patada, 3 especial
    attack_timer: int = 0
    attack_cooldown: int = 0
    attack_has_hit: bool = False
    attack_hits: int = 0
    hurt_timer: int = 0
    counter_timer: int = 0
    passive_timer: int = 0
    attack_boosted: bool = False
    projectile: ProjectileComponent = field(default_factory=ProjectileComponent)
    effect: SpecialEffect = field(default_factory=SpecialEffect)


@dataclass(slots=True)
class AnimationComponent:
    state: FighterState = FighterState.IDLE
    frame: int = 0


@dataclass(slots=True)
class KnockoutComponent:
    active: bool = False
    age: int = 0
    start_x: float = 0.0
    start_y: float = 166.0
    direction: int = 1


@dataclass(slots=True)
class Fighter:
    spec: FighterSpec
    player: int
    x: float
    foot_y: float
    facing: int
    intent: InputIntent = field(default_factory=InputIntent)
    movement: MovementComponent = field(init=False)
    health: HealthComponent = field(default_factory=HealthComponent)
    buffs: BuffComponent = field(default_factory=BuffComponent)
    combat: CombatComponent = field(default_factory=CombatComponent)
    animation: AnimationComponent = field(default_factory=AnimationComponent)
    knockout: KnockoutComponent = field(default_factory=KnockoutComponent)

    def __post_init__(self) -> None:
        self.movement = MovementComponent(self.spec.speed)
        self.health.maximum = self.spec.max_health
        self.health.current = self.spec.max_health
        self.movement.jumps_remaining = 2 if self.spec.ability_kind == "double_jump" else 1


def reset_fighter(fighter: Fighter, x: float, facing: int) -> None:
    """Reutiliza los componentes al reiniciar una ronda."""
    fighter.x = x
    fighter.foot_y = 166.0
    fighter.facing = facing
    fighter.intent.horizontal = 0
    fighter.intent.jump_pressed = False
    fighter.intent.crouch = False
    fighter.intent.guard = False
    fighter.intent.punch_pressed = False
    fighter.intent.kick_pressed = False
    fighter.intent.special_pressed = False
    fighter.intent.interact_pressed = False
    fighter.movement.x_velocity = 0.0
    fighter.movement.y_velocity = 0.0
    fighter.movement.on_ground = True
    fighter.movement.jumps_remaining = 2 if fighter.spec.ability_kind == "double_jump" else 1
    fighter.health.current = fighter.health.maximum
    fighter.buffs.power_charges = 0
    fighter.buffs.speed_timer = 0
    fighter.combat.attack_kind = 0
    fighter.combat.attack_timer = 0
    fighter.combat.attack_cooldown = 0
    fighter.combat.attack_has_hit = False
    fighter.combat.attack_hits = 0
    fighter.combat.hurt_timer = 0
    fighter.combat.counter_timer = 0
    fighter.combat.passive_timer = 0
    fighter.combat.attack_boosted = False
    fighter.combat.projectile.active = False
    fighter.combat.projectile.life = 0
    fighter.combat.projectile.boosted = False
    fighter.combat.effect.clear()
    fighter.animation.state = FighterState.IDLE
    fighter.animation.frame = 0
    fighter.knockout.active = False
    fighter.knockout.age = 0
