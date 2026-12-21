"""Comprueba las hojas incluidas y la selección de fotogramas."""

import json
import struct
import unittest
import zlib
from pathlib import Path

from calvitos.components import FighterState
from calvitos.content import FIGHTERS
from calvitos.sprites import FRAMES, SPRITE_DIR, pose_index


def read_sheet(path):
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("PNG inválido")
    position, compressed, header = 8, bytearray(), None
    while position < len(data):
        size = struct.unpack_from(">I", data, position)[0]
        kind = data[position + 4:position + 8]
        chunk = data[position + 8:position + 8 + size]
        if kind == b"IHDR":
            header = struct.unpack(">IIBBBBB", chunk)
        elif kind == b"IDAT":
            compressed.extend(chunk)
        position += size + 12
    if header != (256, 256, 8, 3, 0, 0, 0):
        raise ValueError(f"Formato inesperado {header}")
    raw = zlib.decompress(compressed)
    if len(raw) != 257 * 256 or any(raw[y * 257] for y in range(256)):
        raise ValueError("Filtro PNG inesperado")
    return [raw[y * 257 + 1:(y + 1) * 257] for y in range(256)]


class SpriteTests(unittest.TestCase):
    def test_every_sheet_has_sixteen_nonempty_frames(self):
        contents = set()
        for spec in FIGHTERS:
            with self.subTest(name=spec.id):
                path = Path(SPRITE_DIR) / f"{spec.id}.png"
                contents.add(path.read_bytes())
                rows = read_sheet(path)
                self.assertTrue(all(max(row) < 16 for row in rows))
                for frame in range(16):
                    x, y = (frame % 4) * 64, (frame // 4) * 64
                    self.assertTrue(any(any(row[x:x + 64]) for row in rows[y:y + 64]), frame)
        self.assertEqual(len(contents), len(FIGHTERS))
        self.assertEqual(set(FRAMES.values()), set(range(16)))

    def test_animation_selection(self):
        self.assertEqual(pose_index(FighterState.WALK, 3, 0, 0, False), FRAMES["walk_1"])
        self.assertEqual(pose_index(FighterState.WALK, 3, 0, 0, True), FRAMES["walk_3"])
        self.assertEqual(pose_index(FighterState.ATTACK, 0, 3, 2, False), FRAMES["special_wind"])
        self.assertEqual(pose_index(FighterState.ATTACK, 0, 3, 8, False), FRAMES["special_hit"])
        for state in FighterState:
            self.assertIn(pose_index(state, 0, 0, 0, False), range(16))

    def test_manifest_matches_runtime(self):
        manifest = json.loads((SPRITE_DIR / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["cell_size"], [64, 64])
        self.assertEqual(manifest["anchor"], [32, 61])
        self.assertEqual(manifest["frames"], sorted(FRAMES, key=FRAMES.get))
        self.assertEqual(set(manifest["fighters"]), {spec.id for spec in FIGHTERS})


if __name__ == "__main__":
    unittest.main()
