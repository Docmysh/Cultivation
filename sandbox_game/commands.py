"""Command parsing and execution."""
from __future__ import annotations

from typing import Callable, Dict, List, Tuple

from .crafting import CraftingStation
from .entities import Player
from .world import World

CommandResult = Tuple[bool, str]


class CommandRegistry:
    """Registers and executes text commands."""

    def __init__(self) -> None:
        self._commands: Dict[str, Callable[[Player, World, CraftingStation, List[str]], CommandResult]] = {}

    def register(
        self,
        name: str,
        handler: Callable[[Player, World, CraftingStation, List[str]], CommandResult],
    ) -> None:
        self._commands[name] = handler

    def execute(
        self, player: Player, world: World, crafting: CraftingStation, raw_command: str
    ) -> CommandResult:
        parts = raw_command.strip().split()
        if not parts:
            return False, "No command entered."
        command_name, *args = parts
        handler = self._commands.get(command_name.lower())
        if not handler:
            return False, f"Unknown command: {command_name}"
        return handler(player, world, crafting, args)

    def build_help(self) -> str:
        commands = sorted(self._commands.keys())
        return "Available commands: " + ", ".join(commands)


def register_default_commands(registry: CommandRegistry) -> None:
    registry.register("look", _handle_look)
    registry.register("move", _handle_move)
    registry.register("gather", _handle_gather)
    registry.register("inventory", _handle_inventory)
    registry.register("craft", _handle_craft)
    registry.register("recipes", _handle_recipes)
    registry.register("help", _handle_help)
    registry.register("rest", _handle_rest)


def _handle_help(
    player: Player, world: World, crafting: CraftingStation, args: List[str]
) -> CommandResult:
    return True, "Type 'look', 'move <direction>', 'gather <resource>', 'recipes', 'craft <item>', 'inventory', or 'rest'."


def _handle_look(
    player: Player, world: World, crafting: CraftingStation, args: List[str]
) -> CommandResult:
    description = world.get_tile(player.x, player.y).description
    surroundings = world.describe_area(player.x, player.y)
    return True, f"You are in {description}.\n{surroundings}"


def _handle_move(
    player: Player, world: World, crafting: CraftingStation, args: List[str]
) -> CommandResult:
    if not args:
        return False, "Usage: move <north|south|east|west>"
    direction = args[0].lower()
    deltas = {
        "north": (0, -1),
        "south": (0, 1),
        "east": (1, 0),
        "west": (-1, 0),
    }
    if direction not in deltas:
        return False, "Unknown direction."
    dx, dy = deltas[direction]
    new_x = player.x + dx
    new_y = player.y + dy
    if not (0 <= new_x < world.width and 0 <= new_y < world.height):
        return False, "You can't travel beyond the world boundary."
    player.move(dx, dy)
    tile = world.get_tile(player.x, player.y)
    return True, f"You move {direction} and arrive at {tile.description}."


def _handle_gather(
    player: Player, world: World, crafting: CraftingStation, args: List[str]
) -> CommandResult:
    if not args:
        return False, "Usage: gather <resource> [amount]"
    resource = args[0].lower()
    amount = 1
    if len(args) > 1 and args[1].isdigit():
        amount = max(1, int(args[1]))
    tile = world.get_tile(player.x, player.y)
    harvested = tile.harvest(resource, amount)
    if harvested == 0:
        return False, f"No {resource} available here."
    player.add_item(resource, harvested)
    return True, f"You gather {harvested}x {resource}."


def _handle_inventory(
    player: Player, world: World, crafting: CraftingStation, args: List[str]
) -> CommandResult:
    return True, player.describe_inventory()


def _handle_craft(
    player: Player, world: World, crafting: CraftingStation, args: List[str]
) -> CommandResult:
    if not args:
        return False, "Usage: craft <recipe_name>"
    recipe_name = " ".join(args)
    return True, crafting.craft(player, recipe_name)


def _handle_recipes(
    player: Player, world: World, crafting: CraftingStation, args: List[str]
) -> CommandResult:
    lines = ["Available recipes:"]
    for recipe in crafting.list_recipes():
        inputs = ", ".join(f"{qty}x {name}" for name, qty in recipe.inputs.items())
        outputs = ", ".join(f"{qty}x {name}" for name, qty in recipe.outputs.items())
        lines.append(f"- {recipe.name}: {recipe.description} ({inputs} -> {outputs})")
    return True, "\n".join(lines)


def _handle_rest(
    player: Player, world: World, crafting: CraftingStation, args: List[str]
) -> CommandResult:
    player.stamina = min(100, player.stamina + 25)
    player.health = min(100, player.health + 10)
    return True, "You rest and recover some stamina and health."
