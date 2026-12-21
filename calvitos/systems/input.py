"""Sistema de lectura de teclado; guarda intenciones para el resto del frame."""

from ..components import Fighter
from ..controls import ControlBindings


def read_player_inputs(fighters: list[Fighter], bindings: ControlBindings) -> None:
    for player_index in range(2):
        fighter = fighters[player_index]
        intent = fighter.intent
        intent.horizontal = int(bindings.is_down(player_index, "right")) - int(
            bindings.is_down(player_index, "left")
        )
        intent.jump_pressed = bindings.just_pressed(player_index, "jump")
        intent.crouch = bindings.is_down(player_index, "down")
        intent.guard = bindings.is_down(player_index, "guard")
        intent.punch_pressed = bindings.just_pressed(player_index, "punch")
        intent.kick_pressed = bindings.just_pressed(player_index, "kick")
        intent.special_pressed = bindings.just_pressed(player_index, "special")
        intent.interact_pressed = bindings.just_pressed(player_index, "interact")
