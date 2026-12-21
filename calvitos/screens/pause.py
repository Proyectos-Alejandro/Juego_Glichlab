"""Pausa del combate."""

import pyxel

from ..drawing import draw_centered, draw_panel
from ..sfx import play_sfx


class PauseScreen:
    def __init__(self, fight) -> None:
        self.fight = fight
        self.music_track = fight.music_track
        self.items = ("SEGUIR", "CONTROLES", "REINICIAR PARTIDA", "MENU PRINCIPAL")
        self.selected = 0

    def update(self, app) -> None:
        if pyxel.btnp(pyxel.KEY_ESCAPE):
            play_sfx(app, "ui_confirm")
            app.change_screen(self.fight)
            return
        if pyxel.btnp(pyxel.KEY_UP):
            self.selected = (self.selected - 1) % len(self.items)
            play_sfx(app, "ui_move")
        elif pyxel.btnp(pyxel.KEY_DOWN):
            self.selected = (self.selected + 1) % len(self.items)
            play_sfx(app, "ui_move")
        if pyxel.btnp(pyxel.KEY_RETURN):
            play_sfx(app, "ui_confirm")
            if self.selected == 0:
                app.change_screen(self.fight)
            elif self.selected == 1:
                from .controls import ControlsScreen

                app.change_screen(ControlsScreen(self))
            elif self.selected == 2:
                from .map_select import MapSelectionScreen

                app.change_screen(
                    MapSelectionScreen(self.fight.picks, self, self.fight.stage_index)
                )
            else:
                from .menu import MenuScreen

                app.change_screen(MenuScreen())

    def draw(self, app) -> None:
        self.fight.draw(app)
        draw_panel(102, 43, 180, 122, 1)
        pyxel.rect(106, 47, 172, 2, 10)
        draw_centered(56, "PAUSA", 10)
        draw_centered(68, "COMBATE DETENIDO", 6)
        for index, item in enumerate(self.items):
            row_y = 88 + index * 16
            selected = index == self.selected
            if selected:
                pyxel.rect(116, row_y - 3, 152, 13, 5)
                pyxel.rect(116, row_y - 3, 3, 13, 10)
            marker = ">" if selected else "-"
            pyxel.text(126, row_y, marker + " " + item, 10 if selected else 7)
        draw_centered(151, "ENTER: ELEGIR   ESC: SEGUIR", 6)
