"""Game entity definitions."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class Tile:
    """A single tile on the game map."""

    name: str
    symbol: str
    description: str
    resources: Dict[str, int]

    def harvest(self, resource: str, amount: int) -> int:
        """Harvest a resource from this tile.

        Parameters
        ----------
        resource:
            The resource name to gather.
        amount:
            The amount requested by the player.

        Returns
        -------
        int
            The actual harvested amount (may be less if the tile lacks resources).
        """

        available = self.resources.get(resource, 0)
        if available <= 0:
            return 0
        harvested = min(amount, available)
        self.resources[resource] = available - harvested
        return harvested


@dataclass
class InventoryItem:
    """Representation of an item in the player's inventory."""

    name: str
    quantity: int = 0


@dataclass
class Player:
    """The main character controlled by the player."""

    name: str
    health: int = 100
    stamina: int = 100
    inventory: Dict[str, InventoryItem] = field(default_factory=dict)
    x: int = 0
    y: int = 0

    def move(self, dx: int, dy: int) -> None:
        self.x += dx
        self.y += dy

    def add_item(self, item_name: str, quantity: int) -> None:
        item = self.inventory.setdefault(item_name, InventoryItem(item_name))
        item.quantity += quantity

    def remove_item(self, item_name: str, quantity: int) -> bool:
        item = self.inventory.get(item_name)
        if not item or item.quantity < quantity:
            return False
        item.quantity -= quantity
        if item.quantity == 0:
            del self.inventory[item_name]
        return True

    def get_item_quantity(self, item_name: str) -> int:
        item = self.inventory.get(item_name)
        return item.quantity if item else 0

    def describe_inventory(self) -> str:
        if not self.inventory:
            return "Inventory is empty."
        lines: List[str] = ["Inventory:"]
        for item in sorted(self.inventory.values(), key=lambda it: it.name):
            lines.append(f"- {item.name}: {item.quantity}")
        return "\n".join(lines)
