"""Pantalla para alternar esquemas y reasignar teclas."""

import pyxel

from ..controls import ACTIONS, KEY_CANDIDATES
from ..drawing import draw_centered, draw_panel
from ..music import MENU_TRACK


class ControlsScreen:
    def __init__(self, return_to) -> None:
        self.return_to = return_to
        self.music_track = getattr(return_to, "music_track", MENU_TRACK)
        self.player = 0
        self.action_index = 0
        self.waiting = False
        self.message = ""
        self.message_timer = 0

    def update(self, app) -> None:
        if self.message_timer > 0:
            self.message_timer -= 1
        if self.waiting:
            if pyxel.btnp(pyxel.KEY_ESCAPE):
                self.waiting = False
                return
            for _label, key in KEY_CANDIDATES:
                if pyxel.btnp(key):
                    action = ACTIONS[self.action_index][0]
                    if app.bindings.set_key(self.player, action, key):
                        self.message = "TECLA GUARDADA"
                    else:
                        self.message = "ESA TECLA YA ESTA ASIGNADA"
                    self.message_timer = 75
                    self.waiting = False
                    break
            return

        if pyxel.btnp(pyxel.KEY_ESCAPE):
            app.change_screen(self.return_to)
            return
        if pyxel.btnp(pyxel.KEY_UP):
            self.action_index = (self.action_index - 1) % len(ACTIONS)
        elif pyxel.btnp(pyxel.KEY_DOWN):
            self.action_index = (self.action_index + 1) % len(ACTIONS)
        if pyxel.btnp(pyxel.KEY_LEFT):
            self.player = 0
        elif pyxel.btnp(pyxel.KEY_RIGHT):
            self.player = 1
        if pyxel.btnp(pyxel.KEY_TAB):
            if app.bindings.toggle_p2_layout():
                self.message = "ESQUEMA DE P2 CAMBIADO"
            else:
                self.message = "EL ESQUEMA CHOCA CON TECLAS DE P1"
            self.message_timer = 75
        if pyxel.btnp(pyxel.KEY_R):
            app.bindings.restore_defaults()
            self.message = "CONTROLES PREDETERMINADOS"
            self.message_timer = 75
        if pyxel.btnp(pyxel.KEY_RETURN) or pyxel.btnp(pyxel.KEY_SPACE):
            self.waiting = True

    def draw(self, app) -> None:
        pyxel.cls(0)
        draw_centered(10, "CONTROLES", 10)
        draw_panel(22, 27, 340, 177, 1)
        pyxel.text(45, 38, "ACCION", 6)
        p1_color = 10 if self.player == 0 else 7
        p2_color = 10 if self.player == 1 else 7
        pyxel.text(172, 38, "JUGADOR 1", p1_color)
        pyxel.text(267, 38, "JUGADOR 2", p2_color)
        for index, (action, label) in enumerate(ACTIONS):
            row_y = 52 + index * 15
            if index == self.action_index:
                pyxel.rect(31, row_y - 2, 322, 13, 5)
                pyxel.rect(31, row_y - 2, 2, 13, 10)
            pyxel.text(45, row_y, label.upper(), 7)
            pyxel.text(184, row_y, app.bindings.label(0, action), 10 if self.player == 0 else 7)
            pyxel.text(282, row_y, app.bindings.label(1, action), 10 if self.player == 1 else 7)
        if self.waiting:
            message = "PULSA LA NUEVA TECLA  (ESC CANCELA)"
        elif self.message_timer > 0:
            message = self.message
        else:
            if app.bindings.p2_layout == "numpad":
                layout = "NUMPAD"
            elif app.bindings.p2_layout == "no_numpad":
                layout = "SIN NUMPAD"
            else:
                layout = "PERSONAL"
            message = "P2 " + layout + "  TAB: ALTERNAR  R: REINICIAR"
        draw_centered(177, message, 10 if self.waiting or self.message_timer > 0 else 6)
        draw_centered(191, "IZQ/DER: JUGADOR  ENTER: CAMBIAR TECLA  ESC: VOLVER", 7)
