"""Carga y reproduce las pistas de fondo del juego con el audio PCM de Pyxel."""

from pathlib import Path

import pyxel

from .content import STAGES


MENU_TRACK = "menu"
FIGHT_FIRST_HALF_TRACK = "fight_first_half"
FIGHT_SECOND_HALF_TRACK = "fight_second_half"

_SOUND_IDS = {
    MENU_TRACK: 61,
    FIGHT_FIRST_HALF_TRACK: 62,
    FIGHT_SECOND_HALF_TRACK: 63,
}
_TRACK_FILES = {
    MENU_TRACK: "menu_theme.ogg",
    FIGHT_FIRST_HALF_TRACK: "fight_maps_1_4.ogg",
    FIGHT_SECOND_HALF_TRACK: "fight_maps_5_8.ogg",
}


def fight_track_for_stage(stage_index: int) -> str:
    """Asigna la mitad inicial/final de mapas a sus respectivas canciones."""
    if not 0 <= stage_index < len(STAGES):
        raise IndexError("El índice del mapa está fuera de rango")
    return (
        FIGHT_FIRST_HALF_TRACK
        if stage_index < len(STAGES) // 2
        else FIGHT_SECOND_HALF_TRACK
    )


class MusicController:
    """Carga las canciones una vez y evita reiniciarlas al cambiar de pantalla."""

    def __init__(self) -> None:
        music_dir = Path(__file__).parent / "assets" / "music"
        for track, filename in _TRACK_FILES.items():
            pyxel.sounds[_SOUND_IDS[track]].pcm(str(music_dir / filename))
        self.current_track: str | None = None

    def play(self, track: str) -> None:
        if track == self.current_track:
            return
        sound_id = _SOUND_IDS[track]
        pyxel.play(0, sound_id, loop=True)
        self.current_track = track
