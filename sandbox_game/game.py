"""Core game loop for the text-based sandbox experience."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Iterable, Optional

from .commands import CommandRegistry, register_default_commands
from .crafting import CraftingStation, Recipe
from .entities import Player
from .world import Biome, World


@dataclass
class GameConfig:
    world_width: int = 8
    world_height: int = 8
    seed: Optional[int] = None
    player_name: str = "Wanderer"


class Game:
    """A simple text-based sandbox game."""

    def __init__(self, config: GameConfig) -> None:
        self.config = config
        self.world = World(config.world_width, config.world_height, seed=config.seed)
        self.player = Player(config.player_name)
        self.crafting = CraftingStation(self._default_recipes())
        self.registry = CommandRegistry()
        register_default_commands(self.registry)
        self._register_biomes()
        self.world.generate()

    def _register_biomes(self) -> None:
        forest = Biome(
            name="a lush forest",
            symbol="F",
            description="a lush forest filled with towering trees",
            resource_distribution={"wood": (1, 4), "berries": (0, 2)},
        )
        lake = Biome(
            name="a tranquil lake",
            symbol="L",
            description="a tranquil lake shimmering in the sunlight",
            resource_distribution={"fish": (0, 3), "water": (2, 5)},
        )
        mountain = Biome(
            name="a rugged mountain",
            symbol="M",
            description="a rugged mountain rich with minerals",
            resource_distribution={"stone": (1, 5), "ore": (0, 2)},
        )
        meadow = Biome(
            name="a serene meadow",
            symbol="S",
            description="a serene meadow blanketed in soft grass",
            resource_distribution={"fiber": (1, 3), "herbs": (0, 2)},
        )
        self.world.register_biomes([forest, lake, mountain, meadow])

    def _default_recipes(self) -> Iterable[Recipe]:
        return [
            Recipe(
                name="campfire",
                description="Provides warmth and can cook food.",
                inputs={"wood": 3, "stone": 1},
                outputs={"campfire": 1},
            ),
            Recipe(
                name="fishing rod",
                description="Allows better gathering of fish.",
                inputs={"wood": 2, "fiber": 2},
                outputs={"fishing rod": 1},
            ),
            Recipe(
                name="healing salve",
                description="Restores health when used.",
                inputs={"herbs": 2, "water": 1},
                outputs={"salve": 1},
            ),
        ]

    def run(self, input_func: Callable[[str], str] = input, output_func: Callable[[str], None] = print) -> None:
        output_func(f"Welcome, {self.player.name}! Type 'help' to see available commands.")
        while True:
            command = input_func("\n> ")
            if command.lower() in {"quit", "exit"}:
                output_func("Farewell, adventurer!")
                break
            success, message = self.registry.execute(self.player, self.world, self.crafting, command)
            if message:
                output_func(message)
            if not success:
                output_func("(Hint: type 'help' for guidance.)")
