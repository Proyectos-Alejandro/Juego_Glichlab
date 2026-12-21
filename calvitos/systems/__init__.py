"""Sistemas independientes que procesan el estado de los luchadores."""

from .animation import update_animation
from .combat import update_combat
from .input import read_player_inputs
from .movement import update_movement

__all__ = ["read_player_inputs", "update_movement", "update_combat", "update_animation"]
