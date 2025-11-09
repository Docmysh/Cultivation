"""World and map generation for the sandbox game."""
from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Dict, Iterable, List, Tuple

from .entities import Tile


@dataclass
class Biome:
    """Biome configuration used to generate tiles."""

    name: str
    symbol: str
    description: str
    resource_distribution: Dict[str, Tuple[int, int]]

    def create_tile(self, rand: random.Random) -> Tile:
        resources = {
            resource: rand.randint(*amount_range)
            for resource, amount_range in self.resource_distribution.items()
        }
        return Tile(self.name, self.symbol, self.description, resources)


class World:
    """A simple 2D world grid composed of tiles."""

    def __init__(self, width: int, height: int, seed: int | None = None) -> None:
        if width <= 0 or height <= 0:
            raise ValueError("World dimensions must be positive integers.")
        self.width = width
        self.height = height
        self.random = random.Random(seed)
        self._biomes: List[Biome] = []
        self._grid: List[List[Tile]] = []

    def register_biomes(self, biomes: Iterable[Biome]) -> None:
        self._biomes = list(biomes)
        if not self._biomes:
            raise ValueError("At least one biome must be registered.")

    def generate(self) -> None:
        if not self._biomes:
            raise RuntimeError("Cannot generate world without biomes.")
        self._grid = []
        for _ in range(self.height):
            row: List[Tile] = []
            for _ in range(self.width):
                biome = self.random.choice(self._biomes)
                row.append(biome.create_tile(self.random))
            self._grid.append(row)

    def get_tile(self, x: int, y: int) -> Tile:
        if not self._grid:
            raise RuntimeError("World has not been generated yet.")
        if not (0 <= x < self.width and 0 <= y < self.height):
            raise IndexError("Coordinates out of bounds.")
        return self._grid[y][x]

    def describe_area(self, x: int, y: int, radius: int = 1) -> str:
        if not self._grid:
            raise RuntimeError("World has not been generated yet.")
        lines: List[str] = []
        for row in range(max(0, y - radius), min(self.height, y + radius + 1)):
            line_chars: List[str] = []
            for col in range(max(0, x - radius), min(self.width, x + radius + 1)):
                line_chars.append(self._grid[row][col].symbol)
            lines.append("".join(line_chars))
        return "\n".join(lines)
