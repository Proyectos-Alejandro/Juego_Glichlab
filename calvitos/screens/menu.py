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
        draw_panel(70, 18, 244, 45, 1)
        draw_centered(27, "CALVETE Y SUS CALVITOS", 10)
        draw_centered(46, "EL TORNEO DEL BARRIO", 7)
        draw_panel(125, 78, 134, 83, 5)
        for index, item in enumerate(self.items):
            color = 10 if index == self.selected else 7
            marker = ">" if index == self.selected else " "
            pyxel.text(154, 91 + index * 19, marker + " " + item, color)
        draw_centered(188, "2 JUGADORES  /  1 TECLADO", 6)
        draw_centered(201, "ENTER: ELEGIR    ESC: SALIR", 5)
