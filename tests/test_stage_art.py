"""Verifica las ilustraciones y las capas animadas de todos los mapas."""

import struct
import unittest
import zlib
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from calvitos.content import STAGES
from calvitos.stage_drawing import MAP_DIR, _ambient
from calvitos.stage_layouts import STAGE_LIGHTS


class StageArtTests(unittest.TestCase):
    def test_all_maps_are_distinct_indexed_pixel_art(self):
        images = set()
        for stage in STAGES:
            with self.subTest(stage=stage.kind):
                data = (Path(MAP_DIR) / f"{stage.kind}.png").read_bytes()
                images.add(data)
                self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
                self.assertEqual(data[12:16], b"IHDR")
                self.assertEqual(struct.unpack_from(">IIBBBBB", data, 16), (384, 224, 8, 3, 0, 0, 0))
                pos, compressed = 8, bytearray()
                while pos < len(data):
                    size = struct.unpack_from(">I", data, pos)[0]
                    if data[pos + 4:pos + 8] == b"IDAT":
                        compressed.extend(data[pos + 8:pos + 8 + size])
                    pos += size + 12
                pixels = zlib.decompress(compressed)
                self.assertEqual(len(pixels), 385 * 224)
                self.assertTrue(all(pixels[y * 385] == 0 for y in range(224)))
                self.assertLess(max(pixels), 16)
        self.assertEqual(len(images), len(STAGES))

    def test_each_scene_has_a_changing_ambient_layer(self):
        def commands(kind, tick):
            calls = []
            recorder = SimpleNamespace(**{
                name: (lambda *args, name=name: calls.append((name, args)))
                for name in ("pset", "line", "rect", "circ", "circb")
            })
            with patch("calvitos.stage_drawing.pyxel", recorder):
                _ambient(kind, tick)
            return calls

        for stage in STAGES:
            with self.subTest(stage=stage.kind):
                self.assertIn(stage.kind, STAGE_LIGHTS)
                self.assertNotEqual(commands(stage.kind, 0), commands(stage.kind, 53))


if __name__ == "__main__":
    unittest.main()
