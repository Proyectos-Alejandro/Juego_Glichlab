"""Flujo de rondas y combate."""

import pyxel

from ..arena import ArenaState
from ..arena_drawing import draw_arena_effects, draw_arena_objects
from ..components import Fighter, FighterState, reset_fighter
from ..content import FIGHTERS, STAGES
from ..drawing import (
    draw_centered,
    draw_fight_hud,
    draw_fighter,
    draw_fighter_pose,
    draw_panel,
    draw_stage,
)
from ..effect_drawing import (
    draw_blood_splatter,
    draw_effects,
    draw_fatality_effect,
    draw_impact_sparks,
    draw_ko_text,
    draw_projectiles,
    draw_victory_celebration,
)
from ..music import fight_track_for_stage
from ..sfx import play_sfx
from ..systems import read_player_inputs, update_animation, update_combat, update_movement
from ..systems.arena import update_arena
from ..systems.finishers import start_knockout, update_knockouts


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
        self.phase_timer = 240
        self.intro_duration = 240
        self.round_winner: int | None = None
        self.match_winner: int | None = None
        self.round_message = ""
        self.round_line = ""
        self.ko_fighters: tuple[int, ...] = ()
        self.ko_timer = 0
        self.finish_age = 0
        self.hitstop_frames = 0
        self.screen_shake_timer = 0
        self.screen_shake_strength = 0
        self.impact_timers = [0, 0]
        self.impact_x = [0.0, 0.0]
        self.impact_y = [0.0, 0.0]
        self.impact_strength = [0, 0]
        self.impact_color = [10, 12]

    def update(self, app) -> None:
        if pyxel.btnp(pyxel.KEY_ESCAPE):
            from .pause import PauseScreen

            app.change_screen(PauseScreen(self))
            return

        if self.hitstop_frames > 0:
            self.hitstop_frames -= 1
            return
        self._advance_impact_effects()

        if self.phase == "intro":
            self.phase_timer -= 1
            if self.phase_timer <= 0:
                self.phase = "playing"
            return

        if self.phase == "finish":
            self.finish_age += 1
            update_knockouts(self.fighters)
            self.phase_timer -= 1
            if self.phase_timer <= 0:
                from .results import ResultsScreen

                app.change_screen(ResultsScreen(self, self.match_winner))
            return

        if self.phase == "between":
            self.phase_timer -= 1
            if self.ko_timer > 0:
                self.ko_timer -= 1
            update_knockouts(self.fighters)
            if self.phase_timer <= 0:
                self.round_number += 1
                reset_fighter(self.fighters[0], 94.0, 1)
                reset_fighter(self.fighters[1], 290.0, -1)
                self.arena.reset_round()
                self.timer_frames = 60 * 60
                self.phase = "intro"
                self.phase_timer = 85
                self.intro_duration = 85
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
        first_damage = first_health - first.health.current
        second_damage = second_health - second.health.current
        if first_damage > 0:
            self._register_impact(0, first_damage, second)
        if second_damage > 0:
            self._register_impact(1, second_damage, first)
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

    def _register_impact(self, target_index: int, damage: int, attacker: Fighter) -> None:
        target = self.fighters[target_index]
        self.impact_timers[target_index] = 12
        self.impact_x[target_index] = target.x + attacker.facing * 4
        self.impact_y[target_index] = target.foot_y - 31
        self.impact_strength[target_index] = min(5, 2 + damage // 8)
        self.impact_color[target_index] = attacker.spec.trim_color
        hitstop = 2 if damage < 14 else 3 if damage < 24 else 4
        self.hitstop_frames = max(self.hitstop_frames, hitstop)
        self.screen_shake_timer = max(self.screen_shake_timer, min(10, 5 + damage // 5))
        self.screen_shake_strength = max(self.screen_shake_strength, min(4, 1 + damage // 8))

    def _advance_impact_effects(self) -> None:
        if self.screen_shake_timer > 0:
            self.screen_shake_timer -= 1
            if self.screen_shake_timer == 0:
                self.screen_shake_strength = 0
        for index in range(2):
            if self.impact_timers[index] > 0:
                self.impact_timers[index] -= 1

    def _apply_screen_shake(self) -> None:
        if self.screen_shake_timer <= 0:
            pyxel.camera(0, 0)
            return
        pattern = (0, 1, -1, 2, -2, 1, 0, -1)
        step = pyxel.frame_count % len(pattern)
        offset_x = pattern[step] * self.screen_shake_strength
        offset_y = pattern[(step + 3) % len(pattern)] * max(1, self.screen_shake_strength // 2)
        pyxel.camera(offset_x, offset_y)

    def _finish_round(self, winner: int | None) -> None:
        self.round_winner = winner
        self.ko_fighters = tuple(
            index for index, fighter in enumerate(self.fighters)
            if fighter.health.current <= 0
        )
        self.ko_timer = 96 if self.ko_fighters else 0
        for index in self.ko_fighters:
            fighter = self.fighters[index]
            opponent = self.fighters[1 - index]
            direction = 1 if fighter.x >= opponent.x else -1
            start_knockout(fighter, direction)
        for fighter in self.fighters:
            fighter.combat.effect.clear()
            fighter.combat.projectile.active = False
            fighter.combat.attack_kind = 0
            fighter.combat.attack_timer = 0
        if winner is not None:
            champion = self.fighters[winner]
            champion.animation.state = FighterState.IDLE
            champion.animation.frame = 0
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
        if self.match_winner is not None:
            self.phase = "finish"
            self.phase_timer = 210
            self.finish_age = 0
        else:
            self.phase = "between"
            self.phase_timer = 150

    def draw(self, app) -> None:
        if self.phase == "intro":
            self._draw_intro()
            return

        self._apply_screen_shake()
        draw_stage(self.stage_index)
        draw_arena_objects(self.arena)
        draw_fight_hud(self.fighters, self.round_number, self.wins, self.timer_frames)
        draw_effects(self.fighters, foreground=False)
        draw_fighter(self.fighters[0])
        draw_fighter(self.fighters[1])
        draw_projectiles(self.fighters)
        draw_effects(self.fighters, foreground=True)
        draw_arena_effects(self.arena, self.fighters, app.bindings)
        for index in range(2):
            if self.impact_timers[index] > 0:
                draw_impact_sparks(
                    self.impact_x[index],
                    self.impact_y[index],
                    12 - self.impact_timers[index],
                    self.impact_strength[index],
                    self.impact_color[index],
                )
        if self.phase == "finish" and self.match_winner is not None:
            winner = self.fighters[self.match_winner]
            loser = self.fighters[1 - self.match_winner]
            if self.finish_age >= 126:
                draw_victory_celebration(winner, self.finish_age - 126)
            if loser.health.current <= 0:
                draw_fatality_effect(loser, self.finish_age)
                draw_blood_splatter(loser, loser.knockout.age, intensity=1.4)
                if self.finish_age < 96:
                    draw_ko_text(loser, self.finish_age)
            pyxel.camera(0, 0)
            return
        if self.phase == "between":
            for index in self.ko_fighters:
                fighter = self.fighters[index]
                draw_blood_splatter(fighter, fighter.knockout.age)
                if self.ko_timer > 0 and fighter.knockout.age < 96:
                    draw_ko_text(fighter, fighter.knockout.age)
        pyxel.camera(0, 0)

    def _draw_intro(self) -> None:
        draw_stage(self.stage_index)
        first, second = self.fighters
        elapsed = self.intro_duration - self.phase_timer
        cinematic = self.round_number == 1 and self.intro_duration >= 200

        if cinematic and elapsed < 44:
            self._draw_cinematic_bars()
            approach = min(1.0, elapsed / 43)
            first_x = round(60 + 34 * approach)
            second_x = round(324 - 34 * approach)
            walk_in = elapsed < 34
            pose = FighterState.WALK if walk_in else FighterState.GUARD
            draw_fighter_pose(first.spec, first_x, 191, 1, pose, elapsed)
            draw_fighter_pose(second.spec, second_x, 191, -1, pose, elapsed)
            draw_centered(7, STAGES[self.stage_index].name.upper(), 10)
            draw_centered(209, "DOS RIVALES  /  UNA PELEA POR DELANTE", 7)
            return

        if cinematic and elapsed < 92:
            self._draw_cinematic_bars()
            shot_age = elapsed - 44
            attacking = 20 <= shot_age < 31
            draw_fighter_pose(
                first.spec,
                154,
                193,
                1,
                FighterState.ATTACK if attacking else FighterState.GUARD,
                shot_age,
                1,
                shot_age - 20 if attacking else 0,
            )
            draw_fighter_pose(second.spec, 336, 193, -1, FighterState.IDLE, elapsed)
            self._draw_intro_caption("P1 / " + first.spec.name.upper(), first.spec.intro)
            return

        if cinematic and elapsed < 140:
            self._draw_cinematic_bars()
            shot_age = elapsed - 92
            attacking = 18 <= shot_age < 30
            draw_fighter_pose(first.spec, 48, 193, 1, FighterState.IDLE, elapsed)
            draw_fighter_pose(
                second.spec,
                230,
                193,
                -1,
                FighterState.ATTACK if attacking else FighterState.GUARD,
                shot_age,
                2,
                shot_age - 18 if attacking else 0,
            )
            self._draw_intro_caption("P2 / " + second.spec.name.upper(), second.spec.intro)
            return

        if cinematic and elapsed < 194:
            self._draw_cinematic_bars()
            draw_fighter_pose(first.spec, 132, 193, 1, FighterState.GUARD, elapsed)
            draw_fighter_pose(second.spec, 252, 193, -1, FighterState.GUARD, elapsed)
            clash_color = 10 if elapsed % 12 < 6 else 12
            pyxel.line(157, 111, 178, 106, clash_color)
            pyxel.line(227, 111, 206, 106, clash_color)
            pyxel.line(178, 106, 184, 111, 7)
            pyxel.line(206, 106, 200, 111, 7)
            draw_centered(98, "VS", 10 if elapsed % 12 < 6 else 7)
            draw_centered(209, self._faceoff_line(), 7)
            return

        self._draw_cinematic_bars()
        draw_fighter_pose(first.spec, 94, 191, 1, FighterState.IDLE, elapsed)
        draw_fighter_pose(second.spec, 290, 191, -1, FighterState.IDLE, elapsed)
        if cinematic:
            draw_panel(137, 72, 110, 53, 1)
            if self.phase_timer > 22:
                draw_centered(84, "ROUND 1", 10)
                draw_centered(105, "PREPARADOS", 7)
            else:
                draw_centered(84, "ROUND 1", 10)
                draw_centered(105, "FIGHT!", 7 if self.phase_timer % 8 < 4 else 10)
        else:
            draw_panel(112, 72, 160, 53, 1)
            if self.phase_timer > 35:
                draw_centered(80, "ROUND " + str(self.round_number), 10)
                draw_centered(100, STAGES[self.stage_index].name.upper(), 7)
            else:
                draw_centered(84, "ROUND " + str(self.round_number), 10)
                draw_centered(105, "FIGHT!", 7 if self.phase_timer % 8 < 4 else 10)

    def _draw_cinematic_bars(self) -> None:
        pyxel.rect(0, 0, 384, 28, 0)
        pyxel.rect(0, 202, 384, 22, 0)
        pyxel.rect(0, 28, 384, 1, 10)
        pyxel.rect(0, 201, 384, 1, 10)

    @staticmethod
    def _draw_intro_caption(label: str, line: str) -> None:
        pyxel.text(12, 6, label[:44], 10)
        pyxel.text(12, 18, line[:88], 7)

    def _faceoff_line(self) -> str:
        first, second = self.fighters
        if first.spec.rivalry_id == second.spec.id:
            return first.spec.rivalry_line[:88]
        if second.spec.rivalry_id == first.spec.id:
            return second.spec.rivalry_line[:88]
        return "NADIE PIENSA DAR UN PASO ATRAS."


__all__ = ["FightScreen"]
