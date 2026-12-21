"""Galería de escenarios con selección independiente para cada jugador."""

import pyxel

from ..content import STAGES
from ..drawing import draw_centered, draw_panel, draw_stage_preview
from ..music import MENU_TRACK
from ..sfx import play_sfx


class MapSelectionScreen:
    music_track = MENU_TRACK

    def __init__(
        self,
        fighter_indices: tuple[int, int],
        return_to,
        initial_stage: int = 0,
    ) -> None:
        self.fighter_indices = fighter_indices
        self.return_to = return_to
        initial_stage %= len(STAGES)
        self.map_picks = [initial_stage, initial_stage]
        self.confirmed = [False, False]

    def update(self, app) -> None:
        if pyxel.btnp(pyxel.KEY_ESCAPE):
            self.return_to.locked = [False, False]
            app.change_screen(self.return_to)
            return

        map_count = len(STAGES)
        for player in range(2):
            changed = False
            if app.bindings.just_pressed(player, "left"):
                self.map_picks[player] = (self.map_picks[player] - 1) % map_count
                changed = True
            elif app.bindings.just_pressed(player, "right"):
                self.map_picks[player] = (self.map_picks[player] + 1) % map_count
                changed = True
            if app.bindings.just_pressed(player, "jump"):
                self.map_picks[player] = (self.map_picks[player] - 4) % map_count
                changed = True
            elif app.bindings.just_pressed(player, "down"):
                self.map_picks[player] = (self.map_picks[player] + 4) % map_count
                changed = True
            if changed:
                self.confirmed[player] = False
                play_sfx(app, "ui_move")
            if app.bindings.just_pressed(player, "punch"):
                self.confirmed[player] = True
                play_sfx(app, "ui_confirm")

        if (
            self.confirmed[0]
            and self.confirmed[1]
            and self.map_picks[0] == self.map_picks[1]
        ):
            from .fight import FightScreen

            app.change_screen(
                FightScreen(
                    self.fighter_indices[0],
                    self.fighter_indices[1],
                    self.map_picks[0],
                )
            )

    def draw(self, app) -> None:
        pyxel.cls(0)
        pyxel.rect(0, 0, 384, 1, 10)
        pyxel.rect(0, 23, 384, 1, 5)
        draw_centered(5, "ELIGE EL ESCENARIO", 10)
        for player in range(2):
            controls = (
                "P" + str(player + 1) + " "
                + app.bindings.label(player, "left") + "/"
                + app.bindings.label(player, "right") + " MAPA  "
                + app.bindings.label(player, "jump") + "/"
                + app.bindings.label(player, "down") + " FILA"
            )
            draw_centered(13 + player * 7, controls, 10 if player == 0 else 12)
        for stage_index, stage in enumerate(STAGES):
            column = stage_index % 4
            row = stage_index // 4
            card_x = 14 + column * 90
            card_y = 27 + row * 47
            p1_selected = self.map_picks[0] == stage_index
            p2_selected = self.map_picks[1] == stage_index
            border_color = 10 if p1_selected else 12 if p2_selected else 5
            pyxel.rect(card_x, card_y, 86, 44, 1)
            pyxel.rectb(card_x, card_y, 86, 44, border_color)
            if p1_selected or p2_selected:
                pyxel.rect(card_x + 2, card_y + 2, 82, 1, border_color)
            draw_stage_preview(stage_index, card_x + 3, card_y + 3, 80, 27)
            pyxel.text(card_x + 5, card_y + 33, stage.short_name, 7)
            if p1_selected:
                pyxel.rect(card_x + 2, card_y + 2, 12, 9, 10)
                pyxel.text(card_x + 4, card_y + 4, "1", 0)
            if p2_selected:
                marker_x = card_x + 72 if p1_selected else card_x + 2
                pyxel.rect(marker_x, card_y + 2, 12, 9, 12)
                pyxel.text(marker_x + 4, card_y + 4, "2", 0)

        self._draw_player_preview(0, 12, 121, app)
        self._draw_player_preview(1, 196, 121, app)
        if self.confirmed[0] and self.confirmed[1] and self.map_picks[0] != self.map_picks[1]:
            message = "MAPAS DISTINTOS: ELEGID EL MISMO PARA COMENZAR"
            color = 8
        elif self.confirmed[0] and self.confirmed[1]:
            message = "MAPA CONFIRMADO"
            color = 10
        else:
            ready1 = "LISTO" if self.confirmed[0] else "ELIGE"
            ready2 = "LISTO" if self.confirmed[1] else "ELIGE"
            message = "P1 " + ready1 + "   P2 " + ready2 + "   CONFIRMAD EL MISMO MAPA"
            color = 7
        draw_centered(201, message, color)
        confirm_text = (
            "P1 " + app.bindings.label(0, "punch") + " / P2 "
            + app.bindings.label(1, "punch") + ": CONFIRMAR    ESC: ATRAS"
        )
        draw_centered(214, confirm_text, 6)

    def _draw_player_preview(self, player: int, x: int, y: int, app) -> None:
        stage = STAGES[self.map_picks[player]]
        color = 10 if player == 0 else 12
        draw_panel(x, y, 176, 76, 1)
        draw_stage_preview(self.map_picks[player], x + 4, y + 4, 168, 37)
        pyxel.rect(x + 7, y + 6, 42, 10, 0)
        pyxel.text(x + 10, y + 8, "P" + str(player + 1) + " MAPA", color)
        pyxel.text(x + 8, y + 44, stage.name, color)
        pyxel.text(x + 8, y + 56, stage.description, 7)
        ready = "LISTO" if self.confirmed[player] else "PENDIENTE"
        pyxel.text(x + 8, y + 66, ready, 10 if self.confirmed[player] else 6)


__all__ = ["MapSelectionScreen"]
