"""Crafting recipes and crafting logic."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List

from .entities import Player


@dataclass(frozen=True)
class Recipe:
    """Definition of a crafting recipe."""

    name: str
    inputs: Dict[str, int]
    outputs: Dict[str, int]
    description: str


class CraftingStation:
    """Crafting logic that can be queried by the command system."""

    def __init__(self, recipes: Iterable[Recipe]) -> None:
        self._recipes: Dict[str, Recipe] = {recipe.name: recipe for recipe in recipes}

    def list_recipes(self) -> List[Recipe]:
        return sorted(self._recipes.values(), key=lambda recipe: recipe.name)

    def craft(self, player: Player, recipe_name: str) -> str:
        recipe = self._recipes.get(recipe_name)
        if not recipe:
            return f"Recipe '{recipe_name}' does not exist."
        for item_name, quantity in recipe.inputs.items():
            if player.get_item_quantity(item_name) < quantity:
                return f"You need {quantity}x {item_name} to craft {recipe.name}."
        for item_name, quantity in recipe.inputs.items():
            player.remove_item(item_name, quantity)
        for item_name, quantity in recipe.outputs.items():
            player.add_item(item_name, quantity)
        return f"Crafted {recipe.name}!"
