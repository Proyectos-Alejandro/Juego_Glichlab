"""Duración y alcance de los efectos de los especiales."""

EFFECT_DURATION = {
    "wave": 30,
    "dash": 20,
    "fire_ring": 24,
    "counter": 48,
    "quake": 32,
    "teleport": 24,
    "heal_burst": 30,
    "bolt": 26,
}
FIRE_EXPANSION_FRAMES = 14


def fire_ring_radius(maximum: float, age: int) -> float:
    """Radio compartido por la onda dibujada y la comprobación de impacto."""
    progress = min(1.0, max(0.0, age / FIRE_EXPANSION_FRAMES))
    return 10.0 + (maximum - 10.0) * (1.0 - (1.0 - progress) ** 2)
