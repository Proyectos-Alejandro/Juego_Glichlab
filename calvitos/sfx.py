"""Efectos de sonido arcade sintetizados con el motor MML de Pyxel."""

import pyxel


_FIRST_SOUND_ID = 39
_FIRST_CHANNEL = 1  # El canal 0 queda reservado para la música de fondo.
_CHANNEL_COUNT = 3

_SOUND_MML = {
    "ui_move": "t200 @1 o4 q4 l32 v5 c e",
    "ui_confirm": "t180 @1 o4 q7 l16 v6 c e g c",
    "fighter_change": "t170 @1 o3 q7 l16 v7 c e g >c",
    "punch": "t200 @0 o2 q3 l16 v7 c >g <c",
    "kick": "t180 @2 o2 q3 l16 v7 f >c <f",
    "hit": "t210 @3 o2 q2 l32 v6 c c",
    "guard": "t180 @0 o3 q5 l16 v6 g c",
    "jump": "t180 @1 o3 q6 l16 v5 c >g",
    "ko": "t150 @0 o3 q7 l8 v7 g e c",
    "special_wave": "t180 @1 o2 q5 l16 v7 c g >c >g",
    "special_dash": "t200 @2 o3 q4 l16 v7 g d >g",
    "special_fire_ring": "t190 @1 o2 q5 l16 v7 c e g >c",
    "special_counter": "t180 @0 o3 q6 l16 v7 f e c",
    "special_quake": "t160 @3 o1 q3 l16 v7 c c g",
    "special_teleport": "t200 @1 o4 q4 l16 v6 g d g",
    "special_heal_burst": "t180 @0 o3 q7 l16 v6 c e g >c",
    "special_bolt": "t190 @2 o3 q4 l16 v7 a >e <a >e",
    "arena_power": "t180 @1 o3 q6 l16 v6 c e g >c",
    "arena_speed": "t210 @1 o4 q4 l32 v5 c e g >c",
    "arena_heal": "t150 @0 o4 q7 l16 v6 g >c e",
    "arena_pulse": "t200 @2 o2 q4 l16 v6 c >g >c",
    "arena_drop": "t160 @1 o5 q5 l16 v5 g e c",
}


class SfxController:
    """Carga los sonidos una vez y reparte la reproducción en tres canales."""

    def __init__(self) -> None:
        self._sound_ids = {}
        for offset, (name, mml) in enumerate(_SOUND_MML.items()):
            sound_id = _FIRST_SOUND_ID + offset
            pyxel.sounds[sound_id].mml(mml)
            self._sound_ids[name] = sound_id
        self._next_channel = _FIRST_CHANNEL

    def play(self, name: str) -> None:
        sound_id = self._sound_ids[name]
        pyxel.play(self._next_channel, sound_id)
        self._next_channel += 1
        if self._next_channel >= _FIRST_CHANNEL + _CHANNEL_COUNT:
            self._next_channel = _FIRST_CHANNEL


def play_sfx(app, name: str) -> None:
    """Reproduce un efecto si la pantalla está conectada a un App con audio."""
    controller = getattr(app, "sfx", None)
    if controller is not None:
        controller.play(name)
