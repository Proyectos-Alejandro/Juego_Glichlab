"""Flujo de rondas y combate."""

import pyxel

from ..arena import ArenaState
from ..arena_drawing import draw_arena_effects, draw_arena_objects
from ..components import Fighter, reset_fighter
from ..content import FIGHTERS, STAGES
from ..drawing import draw_centered, draw_fight_hud, draw_fighter, draw_panel, draw_stage
from ..effect_drawing import draw_effects, draw_projectiles
from ..music import fight_track_for_stage
from ..sfx import play_sfx
from ..systems import read_player_inputs, update_animation, update_combat, update_movement
from ..systems.arena import update_arena


class FightScreen:
    def __init__(self, p1_index: int, p2_index: int, stage_index: int | None = None) -> None:
        self.picks = (p1_index, p2_index)
        self.stage_index = (p1_index + p2_index) % len(STAGES) if stage_index is None else stage_index
        self.arena = ArenaState(STAGES[self.stage_index].kind)
        self.music_track = fight_track_for_stage(self.stage_index)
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

        first, second = self.fighters
        first_health = first.health.current
        second_health = second.health.current
        first_attack_timer = first.combat.attack_timer
        second_attack_timer = second.combat.attack_timer
        first_hurt_timer = first.combat.hurt_timer
        second_hurt_timer = second.combat.hurt_timer
        first_effect_active = first.combat.effect.active
        second_effect_active = second.combat.effect.active
        first_jumps_remaining = first.movement.jumps_remaining
        second_jumps_remaining = second.movement.jumps_remaining

        read_player_inputs(self.fighters, app.bindings)
        update_movement(self.fighters)
        if first.intent.jump_pressed and first.movement.jumps_remaining < first_jumps_remaining:
            play_sfx(app, "jump")
        if second.intent.jump_pressed and second.movement.jumps_remaining < second_jumps_remaining:
            play_sfx(app, "jump")
        update_arena(self.arena, self.fighters)
        for event in self.arena.events:
            play_sfx(app, "arena_" + event)
        update_combat(self.fighters)
        self._play_combat_sounds(
            app, first, first_health, first_attack_timer, first_hurt_timer, first_effect_active
        )
        self._play_combat_sounds(
            app, second, second_health, second_attack_timer, second_hurt_timer, second_effect_active
        )
        update_animation(self.fighters)
        self.timer_frames -= 1

        first_health = first.health.current
        second_health = second.health.current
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

    @staticmethod
    def _play_combat_sounds(
        app,
        fighter: Fighter,
        previous_health: int,
        previous_attack_timer: int,
        previous_hurt_timer: int,
        previous_effect_active: bool,
    ) -> None:
        combat = fighter.combat
        if combat.effect.age == 0 and combat.effect.active and not previous_effect_active:
            play_sfx(app, "special_" + fighter.spec.special_kind)
        elif previous_attack_timer == 0 and combat.attack_timer > 0:
            play_sfx(app, "punch" if combat.attack_kind == 1 else "kick")

        if fighter.health.current < previous_health:
            if fighter.intent.guard and fighter.movement.on_ground:
                play_sfx(app, "guard")
            elif combat.hurt_timer > previous_hurt_timer or not fighter.intent.guard:
                play_sfx(app, "hit")
        if previous_health > 0 and fighter.health.current <= 0:
            play_sfx(app, "ko")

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
