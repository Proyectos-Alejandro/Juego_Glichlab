"""Pruebas de objetos, bonificaciones y orbes sin abrir una ventana."""

import json
import tempfile
import unittest
from pathlib import Path
from random import Random

from calvitos.arena import ArenaState, EnergyDrop, STATION_KINDS, Station
from calvitos.components import Fighter, reset_fighter
from calvitos.content import FIGHTERS, STAGES
from calvitos.controls import ControlBindings, DEFAULT_P1, DEFAULT_P2_NUMPAD, KEY_TO_LABEL
from calvitos.systems.arena import DROP_LIFETIME, STATION_COOLDOWN, grant_effect, update_arena
from calvitos.systems.combat import update_combat
from calvitos.systems.movement import update_movement


class ArenaTests(unittest.TestCase):
    def setUp(self):
        self.arena = ArenaState("dojo", Random(19))
        self.fighters = [Fighter(FIGHTERS[2], 0, 100, 166, 1), Fighter(FIGHTERS[1], 1, 200, 166, -1)]

    def test_every_stage_has_reproducible_stations(self):
        for stage in STAGES:
            with self.subTest(stage=stage.kind):
                first = ArenaState(stage.kind, Random(5))
                second = ArenaState(stage.kind, Random(5))
                self.assertEqual(first.stations, second.stations)
                self.assertEqual(tuple(s.kind for s in first.stations), STATION_KINDS[stage.kind])
                self.assertIn(sum(s.available for s in first.stations), (1, 2, 3))
                self.assertTrue(all(0 <= s.uses <= 3 for s in first.stations))
                self.assertTrue(1320 <= first.next_drop <= 1680)

    def test_station_requires_ground_proximity_and_press(self):
        station = Station(100, "heal", 2)
        self.arena.stations = [station]
        fighter = self.fighters[0]
        fighter.health.current = 30
        update_arena(self.arena, self.fighters)
        self.assertEqual(station.uses, 2)
        fighter.intent.interact_pressed = True
        fighter.movement.on_ground = False
        update_arena(self.arena, self.fighters)
        self.assertEqual(station.uses, 2)
        fighter.movement.on_ground = True
        fighter.x = 121
        update_arena(self.arena, self.fighters)
        self.assertEqual(station.uses, 2)
        fighter.x = 100
        update_arena(self.arena, self.fighters)
        self.assertEqual((station.uses, station.cooldown, fighter.health.current), (1, STATION_COOLDOWN, 45))
        update_arena(self.arena, self.fighters)
        self.assertEqual(station.uses, 1)
        station.cooldown = 1
        update_arena(self.arena, self.fighters)
        self.assertEqual(station.uses, 0)
        self.assertFalse(station.available)

    def test_round_reset_preserves_uses_and_drop_schedule(self):
        self.arena.stations[0] = Station(72, "power", 1, 40, 8)
        self.arena.next_drop = 243
        self.arena.drop = EnergyDrop(100, "heal", 1)
        self.arena.reset_round()
        self.assertEqual(self.arena.stations[0].uses, 1)
        self.assertTrue(self.arena.stations[0].available)
        self.assertEqual(self.arena.next_drop, 243)
        self.assertIsNone(self.arena.drop)

    def test_speed_heal_and_charge_limits(self):
        fighter = self.fighters[0]
        fighter.health.current = fighter.health.maximum - 3
        grant_effect(self.arena, fighter, "heal", True)
        self.assertEqual(fighter.health.current, fighter.health.maximum)
        grant_effect(self.arena, fighter, "speed", False)
        self.assertEqual(fighter.buffs.speed_timer, 240)
        fighter.intent.horizontal = 1
        old_x = fighter.x
        update_movement(self.fighters)
        self.assertAlmostEqual(fighter.x - old_x, fighter.movement.speed * 1.35)
        update_arena(self.arena, self.fighters)
        self.assertEqual(fighter.buffs.speed_timer, 239)
        for _ in range(4):
            grant_effect(self.arena, fighter, "power", False)
        self.assertEqual(fighter.buffs.power_charges, 2)
        reset_fighter(fighter, 94, 1)
        self.assertEqual((fighter.buffs.power_charges, fighter.buffs.speed_timer), (0, 0))

    def test_power_consumed_on_attack_and_increases_damage(self):
        attacker, defender = self.fighters
        defender.x = attacker.x + 20
        grant_effect(self.arena, attacker, "power", True)
        attacker.intent.punch_pressed = True
        update_combat(self.fighters)
        attacker.intent.punch_pressed = False
        self.assertEqual(attacker.buffs.power_charges, 1)
        self.assertTrue(attacker.combat.attack_boosted)
        for _ in range(5):
            update_combat(self.fighters)
        self.assertEqual(defender.health.current, defender.health.maximum - round(attacker.spec.punch_damage * 1.35))

    def test_projectile_keeps_its_boost_after_attack_ends(self):
        attacker = Fighter(FIGHTERS[0], 0, 60, 166, 1)
        defender = Fighter(FIGHTERS[2], 1, 200, 166, -1)
        grant_effect(self.arena, attacker, "power", False)
        attacker.intent.special_pressed = True
        update_combat([attacker, defender])
        attacker.intent.special_pressed = False
        for _ in range(60):
            update_combat([attacker, defender])
        self.assertEqual(defender.health.current, defender.health.maximum - round(attacker.spec.special_damage * 1.35))
        self.assertFalse(attacker.combat.attack_boosted)

    def test_pulse_hits_opponent_and_respects_guard(self):
        attacker, defender = self.fighters
        defender.x = 125
        defender.intent.guard = True
        grant_effect(self.arena, attacker, "pulse", False)
        for _ in range(8):
            update_arena(self.arena, self.fighters)
        self.assertFalse(self.arena.pulses)
        self.assertEqual(defender.health.current, defender.health.maximum - 9 // 4)

    def test_drop_falls_and_is_collected_only_once(self):
        self.arena.next_drop = 1
        update_arena(self.arena, self.fighters)
        self.assertIsNotNone(self.arena.drop)
        self.assertGreater(self.arena.drop.y, -12)
        self.assertEqual(self.arena.drop.kind, "power")
        self.assertIn(self.arena.drop.charges, (1, 2))
        self.assertTrue(1320 <= self.arena.next_drop <= 1680)
        self.arena.drop = EnergyDrop(200, "power", 1, y=145)
        update_arena(self.arena, self.fighters)
        self.assertIsNone(self.arena.drop)
        self.assertEqual(self.fighters[1].buffs.power_charges, 2)
        self.assertEqual(self.fighters[0].buffs.power_charges, 0)
        self.arena.drop = EnergyDrop(200, "power", 2, y=145, charges=1)
        self.fighters[1].buffs.power_charges = 0
        update_arena(self.arena, self.fighters)
        self.assertEqual(self.fighters[1].buffs.power_charges, 1)
        self.arena.drop = EnergyDrop(330, "heal", 2, y=157, age=DROP_LIFETIME - 1)
        update_arena(self.arena, self.fighters)
        self.assertIsNone(self.arena.drop)

    def test_drop_ties_alternate(self):
        for serial in (1, 2):
            self.fighters[0].buffs.power_charges = self.fighters[1].buffs.power_charges = 0
            self.fighters[0].x, self.fighters[1].x = 190, 210
            self.arena.drop = EnergyDrop(200, "power", serial, y=145)
            update_arena(self.arena, self.fighters)
            self.assertEqual(self.fighters[serial % 2].buffs.power_charges, 2)


class ControlMigrationTests(unittest.TestCase):
    def test_old_profile_gets_an_unused_interact_key(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "controls.json"
            players = [{action: KEY_TO_LABEL[key] for action, key in mapping.items() if action != "interact"}
                       for mapping in (DEFAULT_P1, DEFAULT_P2_NUMPAD)]
            players[0]["punch"] = "E"
            path.write_text(json.dumps({"players": players, "p2_layout": "numpad"}), encoding="utf-8")
            controls = ControlBindings.__new__(ControlBindings)
            controls.path = path
            controls.players = [dict(DEFAULT_P1), dict(DEFAULT_P2_NUMPAD)]
            controls.load()
            all_keys = [key for player in controls.players for key in player.values()]
            self.assertEqual(len(all_keys), len(set(all_keys)))
            controls.save()
            self.assertIn("interact", json.loads(path.read_text(encoding="utf-8"))["players"][0])


if __name__ == "__main__":
    unittest.main()
