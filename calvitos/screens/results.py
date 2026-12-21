"""Pantalla de victoria y cierre de historia."""

import pyxel

from ..components import FighterState
from ..drawing import draw_fighter_pose, draw_stage
from ..effect_drawing import (
    draw_blood_splatter,
    draw_fatality_effect,
    draw_ko_text,
    draw_victory_celebration,
)
from ..music import MENU_TRACK
from ..sfx import play_sfx


class ResultsScreen:
    music_track = MENU_TRACK

    def __init__(self, fight, winner: int) -> None:
        self.fight = fight
        self.winner = winner
        self.frame = 0

    def update(self, app) -> None:
        self.frame += 1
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
        draw_victory_celebration(winner, self.frame, 48, 207, 1)
        if loser.health.current <= 0:
            draw_fighter_pose(loser.spec, 336, 207, -1, FighterState.KO, self.frame, 0)
            draw_blood_splatter(loser, loser.knockout.age, 336, 207, 1.4)
            draw_fatality_effect(loser, self.frame % 96, 336, 207)
            if self.frame < 68:
                draw_ko_text(loser, self.frame, 336, 207)
        else:
            draw_fighter_pose(loser.spec, 336, 207, -1, FighterState.IDLE, self.frame, 0)

        pyxel.text(130, 214, "R: REVANCHA  ENTER: MENU", 6)
