"""Pruebas de selección y datos de los escenarios."""

import unittest
from types import SimpleNamespace
from unittest.mock import patch

from calvitos.content import FIGHTERS, STAGES
from calvitos.screens.fight import FightScreen
from calvitos.screens.map_select import MapSelectionScreen


class Bindings:
    def __init__(self):
        self.pressed = set()

    def just_pressed(self, player, action):
        return (player, action) in self.pressed


class MapTests(unittest.TestCase):
    def test_stages_have_unique_ids_and_rendering_kinds(self):
        self.assertEqual(len(STAGES), 8)
        self.assertEqual(len({stage.id for stage in STAGES}), 8)
        self.assertEqual(len({stage.kind for stage in STAGES}), 8)
        self.assertTrue(all(stage.name and stage.description for stage in STAGES))

    @patch("calvitos.screens.map_select.pyxel.btnp", return_value=False)
    def test_both_players_must_confirm_same_map(self, _):
        bindings = Bindings()
        app = SimpleNamespace(bindings=bindings, screen=None)
        app.change_screen = lambda screen: setattr(app, "screen", screen)
        selection = MapSelectionScreen((0, 1), SimpleNamespace(locked=[True, True]))
        bindings.pressed = {(0, "right"), (0, "punch"), (1, "punch")}
        selection.update(app)
        self.assertIsNone(app.screen)
        bindings.pressed = {(1, "right")}
        selection.update(app)
        self.assertFalse(selection.confirmed[1])
        bindings.pressed = {(1, "punch")}
        selection.update(app)
        self.assertIsInstance(app.screen, FightScreen)
        self.assertEqual(app.screen.stage_index, 1)
        self.assertEqual(app.screen.picks, (0, 1))

    def test_every_map_can_start_a_fight(self):
        for index in range(len(STAGES)):
            with self.subTest(stage=index):
                fight = FightScreen(0, len(FIGHTERS) - 1, index)
                self.assertEqual(fight.stage_index, index)


if __name__ == "__main__":
    unittest.main()
