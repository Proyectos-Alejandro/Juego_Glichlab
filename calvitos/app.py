"""Arranque y bucle principal de Pyxel."""

import pyxel

from .controls import ControlBindings
from .drawing import SCREEN_H, SCREEN_W
from .screens.menu import MenuScreen


class App:
    def __init__(self) -> None:
        pyxel.init(
            SCREEN_W,
            SCREEN_H,
            title="Calvete y sus calvitos",
            fps=60,
            quit_key=pyxel.KEY_NONE,
        )
        pyxel.mouse(False)
        self.bindings = ControlBindings()
        self.selected_ids = [0, 1]
        self.screen = MenuScreen()
        pyxel.run(self.update, self.draw)

    def change_screen(self, screen) -> None:
        self.screen = screen

    def update(self) -> None:
        self.screen.update(self)

    def draw(self) -> None:
        self.screen.draw(self)
