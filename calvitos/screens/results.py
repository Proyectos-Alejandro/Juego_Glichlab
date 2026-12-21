"""Pantalla de victoria y cierre de historia."""

import pyxel

from ..components import FighterState
from ..drawing import draw_centered, draw_fighter_pose, draw_panel, draw_stage
from ..music import MENU_TRACK
from ..sfx import play_sfx


class ResultsScreen:
    music_track = MENU_TRACK

    def __init__(self, fight, winner: int) -> None:
        self.fight = fight
        self.winner = winner
        self.frame = 0

    def update(self, app) -> None:
        self.frame = (self.frame + 1) % 24
        if pyxel.btnp(pyxel.KEY_R):
            play_sfx(app, "ui_confirm")
            from .map_select import MapSelectionScreen

            app.change_screen(
                MapSelectionScreen(self.fight.picks, self, self.fight.stage_index)
            )
        elif pyxel.btnp(pyxel.KEY_RETURN) or pyxel.btnp(pyxel.KEY_ESCAPE):
            play_sfx(app, "ui_confirm")
            from .menu import MenuScreen

            app.change_screen(MenuScreen())

    def draw(self, app) -> None:
        draw_stage(self.fight.stage_index)
        winner = self.fight.fighters[self.winner]
        loser = self.fight.fighters[1 - self.winner]
        draw_fighter_pose(winner.spec, 65, 207, 1, FighterState.IDLE, self.frame, 0)
        draw_panel(112, 18, 253, 138, 1)
        pyxel.text(130, 29, "CAMPEON DEL BARRIO", 10)
        pyxel.text(130, 46, winner.spec.name, 7)
        pyxel.text(130, 61, "PUNTUACION " + str(self.fight.wins[0]) + " - " + str(self.fight.wins[1]), 6)
        pyxel.text(124, 81, winner.spec.ending[:56], 7)
        pyxel.text(124, 92, winner.spec.ending[56:112], 7)
        pyxel.text(124, 110, "DERROTA P" + str(loser.player + 1) + " - " + loser.spec.name, 12)
        if loser.spec.rivalry_id == winner.spec.id:
            pyxel.text(124, 128, "RIVAL: " + loser.spec.rivalry_line[:55], 6)
        else:
            pyxel.text(124, 128, "RIVAL: AUN QUEDA MUCHO POR PELEAR.", 6)
        draw_centered(169, "R: REVANCHA", 10)
        draw_centered(184, "ENTER: MENU PRINCIPAL", 7)
        draw_centered(214, "EL BARRIO RECUERDA CADA PELEA", 6)
