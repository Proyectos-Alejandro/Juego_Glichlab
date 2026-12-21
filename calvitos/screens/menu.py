"""Menú principal."""

import pyxel

from ..content import FIGHTERS
from ..drawing import draw_centered, draw_panel, draw_stage, draw_fighter_pose
from ..components import FighterState
from ..music import MENU_TRACK
from ..sfx import play_sfx


class MenuScreen:
    music_track = MENU_TRACK

    def __init__(self) -> None:
        self.items = ("JUGAR", "CONTROLES", "SALIR")
        self.selected = 0
        self.frame = 0

    def update(self, app) -> None:
        self.frame = (self.frame + 1) % 24
        if pyxel.btnp(pyxel.KEY_UP):
            self.selected = (self.selected - 1) % len(self.items)
            play_sfx(app, "ui_move")
        elif pyxel.btnp(pyxel.KEY_DOWN):
            self.selected = (self.selected + 1) % len(self.items)
            play_sfx(app, "ui_move")
        if pyxel.btnp(pyxel.KEY_ESCAPE) or pyxel.btnp(pyxel.KEY_Q):
            pyxel.quit()
        if pyxel.btnp(pyxel.KEY_RETURN) or pyxel.btnp(pyxel.KEY_SPACE):
            play_sfx(app, "ui_confirm")
            if self.selected == 0:
                from .selection import SelectionScreen

                app.change_screen(SelectionScreen())
            elif self.selected == 1:
                from .controls import ControlsScreen

                app.change_screen(ControlsScreen(self))
            else:
                pyxel.quit()

    def draw(self, app) -> None:
        draw_stage(0)
        draw_fighter_pose(FIGHTERS[0], 95, 191, 1, FighterState.IDLE, self.frame, 0)
        draw_fighter_pose(FIGHTERS[1], 289, 191, -1, FighterState.IDLE, self.frame, 0)
        draw_panel(53, 14, 278, 51, 1)
        pyxel.rect(57, 17, 270, 2, 10)
        pyxel.rect(57, 60, 270, 1, 5)
        draw_centered(25, "CALVETE Y SUS CALVITOS", 10)
        draw_centered(44, "ARCADE DE BARRIO  /  COMBATE LOCAL", 7)
        draw_panel(109, 73, 166, 96, 1)
        draw_centered(81, "ELIGE UNA OPCION", 6)
        for index, item in enumerate(self.items):
            row_y = 97 + index * 19
            selected = index == self.selected
            if selected:
                pyxel.rect(121, row_y - 3, 142, 15, 5)
                pyxel.rect(121, row_y - 3, 3, 15, 10)
            color = (10 if self.frame < 12 else 7) if selected else 6
            marker = ">" if selected else "-"
            pyxel.text(135, row_y, marker, color)
            pyxel.text(148, row_y, item, color)
        draw_panel(77, 201, 230, 18, 1)
        draw_centered(207, "2 JUGADORES / ENTER: ELEGIR / ESC: SALIR", 6)
