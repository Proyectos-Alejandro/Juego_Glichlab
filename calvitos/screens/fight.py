"""Flujo de rondas y combate."""

import pyxel

from ..arena import ArenaState
from ..arena_drawing import draw_arena_effects, draw_arena_objects
from ..components import Fighter, reset_fighter
from ..content import FIGHTERS, STAGES
from ..drawing import draw_centered, draw_fight_hud, draw_fighter, draw_panel, draw_stage
from ..effect_drawing import draw_effects, draw_projectiles
from ..systems import read_player_inputs, update_animation, update_combat, update_movement
from ..systems.arena import update_arena


class FightScreen:
    def __init__(self, p1_index: int, p2_index: int, stage_index: int | None = None) -> None:
        self.picks = (p1_index, p2_index)
        self.stage_index = (p1_index + p2_index) % len(STAGES) if stage_index is None else stage_index
        self.arena = ArenaState(STAGES[self.stage_index].kind)
        self.fighters = [
            Fighter(FIGHTERS[p1_index], 0, 94.0, 166.0, 1),
            Fighter(FIGHTERS[p2_index], 1, 290.0, 166.0, -1),
        ]
        self.wins = [0, 0]
        self.round_number = 1
        self.timer_frames = 60 * 60
        self.phase = "intro"
        self.phase_timer = 100
        self.round_winner: int | None = None
        self.match_winner: int | None = None
        self.round_message = ""
        self.round_line = ""

    def update(self, app) -> None:
        if pyxel.btnp(pyxel.KEY_ESCAPE):
            from .pause import PauseScreen

            app.change_screen(PauseScreen(self))
            return

        if self.phase == "intro":
            self.phase_timer -= 1
            if self.phase_timer <= 0:
                self.phase = "playing"
            return

        if self.phase == "between":
            self.phase_timer -= 1
            if self.phase_timer <= 0:
                if self.match_winner is not None:
                    from .results import ResultsScreen

                    app.change_screen(ResultsScreen(self, self.match_winner))
                    return
                self.round_number += 1
                reset_fighter(self.fighters[0], 94.0, 1)
                reset_fighter(self.fighters[1], 290.0, -1)
                self.arena.reset_round()
                self.timer_frames = 60 * 60
                self.phase = "intro"
                self.phase_timer = 85
            return

        read_player_inputs(self.fighters, app.bindings)
        update_movement(self.fighters)
        update_arena(self.arena, self.fighters)
        update_combat(self.fighters)
        update_animation(self.fighters)
        self.timer_frames -= 1

        first_health = self.fighters[0].health.current
        second_health = self.fighters[1].health.current
        if first_health <= 0 and second_health <= 0:
            self._finish_round(None)
        elif first_health <= 0:
            self._finish_round(1)
        elif second_health <= 0:
            self._finish_round(0)
        elif self.timer_frames <= 0:
            if first_health > second_health:
                self._finish_round(0)
            elif second_health > first_health:
                self._finish_round(1)
            else:
                self._finish_round(None)

    def _finish_round(self, winner: int | None) -> None:
        self.round_winner = winner
        if winner is None:
            self.round_message = "EMPATE"
            self.round_line = "NADIE CEDE. OTRA VEZ AL CENTRO."
        else:
            self.wins[winner] += 1
            winning_spec = self.fighters[winner].spec
            losing_spec = self.fighters[1 - winner].spec
            self.round_message = f"P{winner + 1} GANA EL ASALTO"
            if winning_spec.rivalry_id == losing_spec.id:
                self.round_line = winning_spec.rivalry_line
            else:
                self.round_line = winning_spec.intro
            if self.wins[winner] >= 2:
                self.match_winner = winner
        self.phase = "between"
        self.phase_timer = 105

    def draw(self, app) -> None:
        draw_stage(self.stage_index)
        draw_arena_objects(self.arena)
        draw_fight_hud(self.fighters, self.round_number, self.wins, self.timer_frames)
        draw_effects(self.fighters, foreground=False)
        draw_fighter(self.fighters[0])
        draw_fighter(self.fighters[1])
        draw_projectiles(self.fighters)
        draw_effects(self.fighters, foreground=True)
        draw_arena_effects(self.arena, self.fighters, app.bindings)
        if self.phase == "intro":
            draw_panel(44, 53, 296, 50, 1)
            if self.phase_timer > 35:
                pyxel.text(55, 62, self.fighters[0].spec.intro[:68], 7)
                pyxel.text(55, 74, self.fighters[1].spec.intro[:68], 7)
                pyxel.text(55, 89, STAGES[self.stage_index].name, 10)
            else:
                draw_centered(69, "ROUND " + str(self.round_number), 10)
                draw_centered(84, "FIGHT!", 7)
        elif self.phase == "between":
            draw_panel(39, 61, 306, 47, 1)
            draw_centered(70, self.round_message, 10)
            draw_centered(88, self.round_line[:72], 7)
            if self.match_winner is not None:
                draw_centered(101, "COMBATE DECISIVO", 6)


__all__ = ["FightScreen"]
