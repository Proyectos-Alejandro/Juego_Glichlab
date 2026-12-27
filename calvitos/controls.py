"""Esquemas de teclado y reasignación persistente de teclas."""

import json
from pathlib import Path

import pyxel


ACTIONS = (
    ("left", "Izquierda"),
    ("right", "Derecha"),
    ("jump", "Saltar"),
    ("down", "Agacharse"),
    ("punch", "Puno"),
    ("kick", "Patada"),
    ("special", "Especial"),
    ("guard", "Defender"),
    ("interact", "Interactuar"),
)

KEY_CANDIDATES = (
    ("A", pyxel.KEY_A), ("B", pyxel.KEY_B), ("C", pyxel.KEY_C),
    ("D", pyxel.KEY_D), ("E", pyxel.KEY_E), ("F", pyxel.KEY_F),
    ("G", pyxel.KEY_G), ("H", pyxel.KEY_H), ("I", pyxel.KEY_I),
    ("J", pyxel.KEY_J), ("K", pyxel.KEY_K), ("L", pyxel.KEY_L),
    ("M", pyxel.KEY_M), ("N", pyxel.KEY_N), ("O", pyxel.KEY_O),
    ("P", pyxel.KEY_P), ("Q", pyxel.KEY_Q), ("R", pyxel.KEY_R),
    ("S", pyxel.KEY_S), ("T", pyxel.KEY_T), ("U", pyxel.KEY_U),
    ("V", pyxel.KEY_V), ("W", pyxel.KEY_W), ("X", pyxel.KEY_X),
    ("Y", pyxel.KEY_Y), ("Z", pyxel.KEY_Z),
    ("0", pyxel.KEY_0), ("1", pyxel.KEY_1), ("2", pyxel.KEY_2),
    ("3", pyxel.KEY_3), ("4", pyxel.KEY_4), ("5", pyxel.KEY_5),
    ("6", pyxel.KEY_6), ("7", pyxel.KEY_7), ("8", pyxel.KEY_8),
    ("9", pyxel.KEY_9),
    ("ESPACIO", pyxel.KEY_SPACE), ("Shift izq.", pyxel.KEY_LSHIFT),
    ("Shift der.", pyxel.KEY_RSHIFT),
    ("Num 0", pyxel.KEY_KP_0), ("Num 1", pyxel.KEY_KP_1),
    ("Num 2", pyxel.KEY_KP_2), ("Num 3", pyxel.KEY_KP_3),
    ("Num 4", pyxel.KEY_KP_4), ("Num 5", pyxel.KEY_KP_5),
    ("Num 6", pyxel.KEY_KP_6), ("Num 7", pyxel.KEY_KP_7),
    ("Num 8", pyxel.KEY_KP_8), ("Num 9", pyxel.KEY_KP_9),
    ("F1", pyxel.KEY_F1), ("F2", pyxel.KEY_F2), ("F3", pyxel.KEY_F3),
    ("F4", pyxel.KEY_F4), ("F5", pyxel.KEY_F5), ("F6", pyxel.KEY_F6),
    ("F7", pyxel.KEY_F7), ("F8", pyxel.KEY_F8), ("F9", pyxel.KEY_F9),
    ("F10", pyxel.KEY_F10), ("F11", pyxel.KEY_F11), ("F12", pyxel.KEY_F12),
    ("IZQ", pyxel.KEY_LEFT), ("DER", pyxel.KEY_RIGHT),
    ("ARR", pyxel.KEY_UP), ("ABA", pyxel.KEY_DOWN),
)

KEY_TO_LABEL = {key: label for label, key in KEY_CANDIDATES}
LABEL_TO_KEY = {label: key for label, key in KEY_CANDIDATES}

DEFAULT_P1 = {
    "left": pyxel.KEY_A, "right": pyxel.KEY_D, "jump": pyxel.KEY_W,
    "down": pyxel.KEY_S, "punch": pyxel.KEY_F, "kick": pyxel.KEY_G,
    "special": pyxel.KEY_H, "guard": pyxel.KEY_LSHIFT,
    "interact": pyxel.KEY_E,
}
DEFAULT_P2_NUMPAD = {
    "left": pyxel.KEY_LEFT, "right": pyxel.KEY_RIGHT, "jump": pyxel.KEY_UP,
    "down": pyxel.KEY_DOWN, "punch": pyxel.KEY_KP_1, "kick": pyxel.KEY_KP_2,
    "special": pyxel.KEY_KP_3, "guard": pyxel.KEY_KP_0,
    "interact": pyxel.KEY_KP_4,
}
DEFAULT_P2_NO_NUMPAD = {
    "left": pyxel.KEY_J, "right": pyxel.KEY_L, "jump": pyxel.KEY_I,
    "down": pyxel.KEY_K, "punch": pyxel.KEY_U, "kick": pyxel.KEY_O,
    "special": pyxel.KEY_P, "guard": pyxel.KEY_RSHIFT,
    "interact": pyxel.KEY_M,
}


class ControlBindings:
    """Guarda dos mapas de acciones y los persiste fuera del repositorio."""

    def __init__(self) -> None:
        self.players = [dict(DEFAULT_P1), dict(DEFAULT_P2_NO_NUMPAD)]
        self.p2_layout = "no_numpad"
        self.path = Path.home() / ".calvete_y_sus_calvitos_controls.json"
        self.load()

    def load(self) -> None:
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            raw_players = data.get("players", ())
            layout = data.get("p2_layout", "custom")
            migrated = False
            for player_index in range(2):
                if player_index >= len(raw_players):
                    continue
                raw_map = raw_players[player_index]
                for action, _label in ACTIONS:
                    key_label = raw_map.get(action)
                    if key_label in LABEL_TO_KEY:
                        self.players[player_index][action] = LABEL_TO_KEY[key_label]
                if (
                    player_index == 1
                    and data.get("p2_layout") == "numpad"
                    and all(
                        raw_map.get(action) == KEY_TO_LABEL[key]
                        for action, key in DEFAULT_P2_NUMPAD.items()
                        if action != "interact"
                    )
                ):
                    self.players[1] = dict(DEFAULT_P2_NO_NUMPAD)
                    layout = "no_numpad"
                    migrated = True
            self.p2_layout = layout
            # Los perfiles anteriores no incluyen la acción de interacción.
            for player_index in range(2):
                raw_map = raw_players[player_index] if player_index < len(raw_players) else {}
                if "interact" in raw_map:
                    continue
                used = {
                    key for index, player in enumerate(self.players)
                    for action, key in player.items() if action != "interact" or index != player_index
                }
                preferred = (pyxel.KEY_M if player_index == 1 and self.p2_layout == "no_numpad"
                             else self.players[player_index]["interact"])
                self.players[player_index]["interact"] = next(
                    (key for key in (preferred, *(key for _, key in KEY_CANDIDATES)) if key not in used),
                    preferred,
                )
            if migrated:
                self.save()
        except (OSError, ValueError, TypeError, AttributeError):
            return

    def save(self) -> None:
        try:
            data = {"players": [], "p2_layout": self.p2_layout}
            for player in self.players:
                player_data = {}
                for action, _label in ACTIONS:
                    player_data[action] = KEY_TO_LABEL.get(player[action], "A")
                data["players"].append(player_data)
            self.path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        except OSError:
            return

    def key(self, player: int, action: str) -> int:
        return self.players[player][action]

    def label(self, player: int, action: str) -> str:
        return KEY_TO_LABEL.get(self.key(player, action), "?")

    def is_down(self, player: int, action: str) -> bool:
        return pyxel.btn(self.key(player, action))

    def just_pressed(self, player: int, action: str) -> bool:
        return pyxel.btnp(self.key(player, action))

    def conflicts(self, key: int, player: int, action: str) -> bool:
        for player_index in range(2):
            player_map = self.players[player_index]
            for other_action, _label in ACTIONS:
                if player_index == player and other_action == action:
                    continue
                if player_map[other_action] == key:
                    return True
        return False

    def set_key(self, player: int, action: str, key: int) -> bool:
        if self.conflicts(key, player, action):
            return False
        self.players[player][action] = key
        if player == 1:
            self.p2_layout = "custom"
        self.save()
        return True

    def toggle_p2_layout(self) -> bool:
        if self.p2_layout == "numpad":
            next_layout = DEFAULT_P2_NO_NUMPAD
            next_name = "no_numpad"
        else:
            next_layout = DEFAULT_P2_NUMPAD
            next_name = "numpad"
        for action, _label in ACTIONS:
            candidate_key = next_layout[action]
            for p1_action, _p1_label in ACTIONS:
                if self.players[0][p1_action] == candidate_key:
                    return False
        self.players[1] = dict(next_layout)
        self.p2_layout = next_name
        self.save()
        return True

    def restore_defaults(self) -> None:
        self.players[0] = dict(DEFAULT_P1)
        self.players[1] = dict(DEFAULT_P2_NO_NUMPAD)
        self.p2_layout = "no_numpad"
        self.save()
