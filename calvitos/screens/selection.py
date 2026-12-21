"""Selección simultánea de luchadores."""

import pyxel

from ..components import FighterState
from ..content import FIGHTERS
from ..drawing import draw_centered, draw_character_card, draw_panel, draw_stage
from ..music import MENU_TRACK
from ..sfx import play_sfx


class SelectionScreen:
    music_track = MENU_TRACK

    def __init__(self) -> None:
        self.picks = [0, 1]
        self.locked = [False, False]

    def update(self, app) -> None:
        if pyxel.btnp(pyxel.KEY_ESCAPE):
            from .menu import MenuScreen

            app.change_screen(MenuScreen())
            return

        for player in range(2):
            if self.locked[player]:
                continue
            if app.bindings.just_pressed(player, "left"):
                self.picks[player] = (self.picks[player] - 1) % len(FIGHTERS)
                play_sfx(app, "fighter_change")
            elif app.bindings.just_pressed(player, "right"):
                self.picks[player] = (self.picks[player] + 1) % len(FIGHTERS)
                play_sfx(app, "fighter_change")
            if app.bindings.just_pressed(player, "punch"):
                self.locked[player] = True
                play_sfx(app, "ui_confirm")

        if self.locked[0] and self.locked[1]:
            app.selected_ids[0] = self.picks[0]
            app.selected_ids[1] = self.picks[1]
            from .map_select import MapSelectionScreen

            app.change_screen(MapSelectionScreen(tuple(self.picks), self))

    def draw(self, app) -> None:
        draw_stage(0)
        pyxel.rect(0, 0, 384, 30, 0)
        pyxel.rect(12, 6, 3, 12, 10)
        pyxel.rect(369, 6, 3, 12, 12)
        draw_centered(8, "ELIGE TU LUCHADOR", 10)
        p1_left = app.bindings.label(0, "left")
        p1_right = app.bindings.label(0, "right")
        p2_left = app.bindings.label(1, "left")
        p2_right = app.bindings.label(1, "right")
        pyxel.rect(10, 23, 82, 10, 1)
        pyxel.rect(292, 23, 82, 10, 1)
        pyxel.text(14, 24, "P1 " + p1_left + "/" + p1_right, 10)
        pyxel.text(298, 24, "P2 " + p2_left + "/" + p2_right, 12)
        draw_character_card(
            FIGHTERS[self.picks[0]], 36, 35, self.picks[0] >= 0,
            self.locked[0], "P1 " + str(self.picks[0] + 1) + "/" + str(len(FIGHTERS)),
        )
        draw_character_card(
            FIGHTERS[self.picks[1]], 206, 35, self.picks[1] >= 0,
            self.locked[1], "P2 " + str(self.picks[1] + 1) + "/" + str(len(FIGHTERS)),
        )
        draw_panel(22, 151, 340, 63, 1)
        first = FIGHTERS[self.picks[0]]
        second = FIGHTERS[self.picks[1]]
        pyxel.text(34, 157, "PV " + str(first.max_health) + " VEL " + f"{first.speed:.2f}", 10)
        pyxel.text(204, 157, "PV " + str(second.max_health) + " VEL " + f"{second.speed:.2f}", 12)
        pyxel.text(34, 168, "PUNO " + str(first.punch_damage) + " PAT " + str(first.kick_damage), 7)
        pyxel.text(204, 168, "PUNO " + str(second.punch_damage) + " PAT " + str(second.kick_damage), 7)
        pyxel.text(34, 179, "ESP " + first.special_name.upper(), first.trim_color)
        pyxel.text(204, 179, "ESP " + second.special_name.upper(), second.trim_color)
        pyxel.text(34, 190, "HAB " + first.ability_name.upper(), 7)
        pyxel.text(204, 190, "HAB " + second.ability_name.upper(), 7)
        pyxel.text(34, 201, first.motivation[:34], 6)
        pyxel.text(204, 201, second.motivation[:34], 6)
        pyxel.text(25, 211, "SIGUIENTE: ELEGIR EL MAPA DEL COMBATE", 10)
        confirm_text = (
            "P1 " + app.bindings.label(0, "punch") + " / P2 "
            + app.bindings.label(1, "punch") + ": CONFIRMAR    ESC: VOLVER"
        )
        draw_centered(219, confirm_text, 6)
