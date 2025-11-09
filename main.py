"""Entry point for the sandbox game."""
from __future__ import annotations

from sandbox_game.game import Game, GameConfig


def main() -> None:
    game = Game(GameConfig())
    game.run()


if __name__ == "__main__":
    main()
