"""Pruebas de especiales sin abrir una ventana de Pyxel."""

import unittest

from calvitos.components import Fighter, reset_fighter
from calvitos.content import FIGHTERS
from calvitos.systems.combat import update_combat
from calvitos.systems.effects import EFFECT_DURATION, fire_ring_radius


class SpecialTests(unittest.TestCase):
    def setUp(self):
        self.specs = {spec.id: spec for spec in FIGHTERS}

    def fighters(self, name, distance=100, height=0):
        attacker = Fighter(self.specs[name], 0, 180, 166, 1)
        defender = Fighter(self.specs["calvete"], 1, 180 + distance, 166 - height, -1 if distance > 0 else 1)
        return attacker, defender

    def activate(self, attacker, defender, frames=1):
        attacker.intent.special_pressed = True
        update_combat([attacker, defender])
        attacker.intent.special_pressed = False
        for _ in range(frames - 1):
            update_combat([attacker, defender])

    def test_every_special_starts_and_expires(self):
        for name, spec in self.specs.items():
            with self.subTest(name=name):
                attacker, defender = self.fighters(name, 100)
                self.activate(attacker, defender)
                self.assertTrue(attacker.combat.effect.active)
                self.assertEqual(attacker.combat.effect.duration, EFFECT_DURATION[spec.special_kind])
                attacker.combat.effect.age = attacker.combat.effect.duration - 1
                update_combat([attacker, defender])
                self.assertFalse(attacker.combat.effect.active)
                reset_fighter(attacker, 180, 1)
                self.assertFalse(attacker.combat.effect.active)

    def test_fire_ring_hits_once_on_either_side(self):
        for distance in (-40, 40):
            with self.subTest(distance=distance):
                attacker, defender = self.fighters("chispa", distance)
                self.activate(attacker, defender, 20)
                self.assertEqual(defender.health.current, defender.health.maximum - attacker.spec.special_damage)
                self.assertEqual(1 if defender.movement.x_velocity > 0 else -1, 1 if distance > 0 else -1)

    def test_fire_ring_does_not_hit_far_or_high_targets(self):
        for distance, height in ((80, 0), (15, 70)):
            with self.subTest(distance=distance, height=height):
                attacker, defender = self.fighters("chispa", distance, height)
                self.activate(attacker, defender, 20)
                self.assertEqual(defender.health.current, defender.health.maximum)

    def test_fire_radius_expands_and_stops(self):
        self.assertLess(fire_ring_radius(54, 0), fire_ring_radius(54, 7))
        self.assertEqual(fire_ring_radius(54, 14), 54)
        self.assertEqual(fire_ring_radius(54, 24), 54)

    def test_bounce_and_shield_start(self):
        attacker, defender = self.fighters("calvito")
        self.activate(attacker, defender)
        self.assertFalse(attacker.movement.on_ground)
        self.assertLess(attacker.movement.y_velocity, 0)
        attacker, defender = self.fighters("bigotes")
        self.activate(attacker, defender)
        self.assertGreater(attacker.combat.counter_timer, 0)


if __name__ == "__main__":
    unittest.main()
