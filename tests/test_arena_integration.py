"""Comprueba la conexión entre el combate, las estaciones y el audio."""

import unittest
from types import SimpleNamespace
from unittest.mock import patch

from calvitos.arena import EnergyDrop, Station
from calvitos.music import _SOUND_IDS, fight_track_for_stage
from calvitos.screens.fight import FightScreen
from calvitos.sfx import _FIRST_SOUND_ID, _SOUND_MML


class Bindings:
    def __init__(self):
        self.pressed = set()

    def is_down(self, player, action):
        return False

    def just_pressed(self, player, action):
        return (player, action) in self.pressed


class ArenaIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.sounds = []
        self.bindings = Bindings()
        self.app = SimpleNamespace(bindings=self.bindings, sfx=SimpleNamespace(play=self.sounds.append))
        self.fight = FightScreen(0, 1, 0)
        self.fight.phase = "playing"

    @patch("calvitos.screens.fight.pyxel.btnp", return_value=False)
    def test_interaction_plays_sound_and_grants_power(self, _):
        self.fight.arena.stations = [Station(94, "power", 1)]
        self.bindings.pressed = {(0, "interact")}
        self.fight.update(self.app)
        self.assertEqual(self.fight.fighters[0].buffs.power_charges, 1)
        self.assertIn("arena_power", self.sounds)

    @patch("calvitos.screens.fight.pyxel.btnp", return_value=False)
    def test_drop_and_pickup_play_separate_sounds(self, _):
        self.fight.arena.next_drop = 1
        self.fight.update(self.app)
        self.assertIn("arena_drop", self.sounds)
        self.fight.arena.drop = EnergyDrop(94, "power", 1, y=145, charges=2)
        self.fight.update(self.app)
        self.assertIn("arena_power", self.sounds)
        self.assertEqual(self.fight.fighters[0].buffs.power_charges, 2)

    def test_sound_banks_and_stage_music_do_not_overlap(self):
        effects = set(range(_FIRST_SOUND_ID, _FIRST_SOUND_ID + len(_SOUND_MML)))
        self.assertFalse(effects & set(_SOUND_IDS.values()))
        self.assertLessEqual(max(effects), 63)
        for event in ("power", "speed", "heal", "pulse", "drop"):
            self.assertIn("arena_" + event, _SOUND_MML)
        for index in range(8):
            self.assertEqual(FightScreen(0, 1, index).music_track, fight_track_for_stage(index))


if __name__ == "__main__":
    unittest.main()
