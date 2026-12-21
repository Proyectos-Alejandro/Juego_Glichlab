"""Estado de los objetos interactivos y las caídas de cada combate."""

from dataclasses import dataclass, field
from random import Random

STATION_X = (72, 192, 312)
STATION_KINDS = {
    "dojo": ("power", "heal", "speed"),
    "street": ("speed", "pulse", "power"),
    "market": ("heal", "power", "pulse"),
    "industrial": ("speed", "pulse", "power"),
    "coast": ("heal", "speed", "pulse"),
    "rooftop": ("pulse", "speed", "power"),
    "festival": ("heal", "pulse", "power"),
    "forest": ("speed", "heal", "power"),
}
EFFECT_KINDS = ("power", "speed", "heal", "pulse")
EFFECT_COLORS = {"power": 10, "speed": 12, "heal": 14, "pulse": 6}
EFFECT_LABELS = {"power": "POTENCIA", "speed": "IMPULSO", "heal": "SALUD", "pulse": "PULSO"}


@dataclass(slots=True)
class Station:
    x: int
    kind: str
    uses: int
    cooldown: int = 0
    flash: int = 0

    @property
    def available(self) -> bool:
        return self.uses > 0 and self.cooldown == 0


@dataclass(slots=True)
class EnergyDrop:
    x: float
    kind: str
    serial: int
    y: float = -12.0
    velocity: float = 0.0
    age: int = 0
    charges: int = 2


@dataclass(slots=True)
class EnergyPulse:
    owner: int
    x: float
    y: float
    velocity: float
    damage: int
    life: int = 36


@dataclass(slots=True)
class ArenaNotice:
    x: float
    y: float
    kind: str
    age: int = 0


@dataclass
class ArenaState:
    stage_kind: str
    rng: Random = field(default_factory=Random, repr=False)
    stations: list[Station] = field(init=False)
    drop: EnergyDrop | None = None
    next_drop: int = 0
    drop_serial: int = 0
    pulses: list[EnergyPulse] = field(default_factory=list)
    notices: list[ArenaNotice] = field(default_factory=list)
    events: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        enabled = set(self.rng.sample(range(3), self.rng.randint(1, 3)))
        self.stations = [
            Station(x, kind, self.rng.randint(1, 3) if index in enabled else 0)
            for index, (x, kind) in enumerate(zip(STATION_X, STATION_KINDS[self.stage_kind]))
        ]
        self.next_drop = self.rng.randint(1320, 1680)
        self.reset_round()

    def reset_round(self) -> None:
        """Conserva las cargas de las estaciones durante todo el combate."""
        for station in self.stations:
            station.cooldown = station.flash = 0
        self.drop = None
        self.pulses.clear()
        self.notices.clear()
        self.events.clear()

    def nearest_station(self, x: float, distance: float = 20) -> Station | None:
        nearby = [s for s in self.stations if s.available and abs(s.x - x) <= distance]
        return min(nearby, key=lambda s: abs(s.x - x), default=None)
