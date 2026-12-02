import json
from pathlib import Path
from src.entities.player import Player

SAVE_FILE = Path("save_data.json")


def has_save() -> bool:
    return SAVE_FILE.exists()


def save_game(player: Player, opened_chests: set[tuple[int, int]], boss_defeated: bool):
    data = {
        "player": {
            "pos": [player.pos.x, player.pos.y],
            "facing": player.facing,
            "level": player.level,
            "max_hp": player.max_hp,
            "hp": player.hp,
            "max_mp": player.max_mp,
            "mp": player.mp,
            "base_atk": player.base_atk,
            "base_def": player.base_def,
            "exp": player.exp,
            "next_exp": player.next_exp,
            "weapon_name": player.weapon_name,
            "weapon_atk": player.weapon_atk,
            "inventory": list(player.inventory),
        },
        "world": {
            "opened_chests": [list(coord) for coord in opened_chests],
            "boss_defeated": boss_defeated,
        },
    }
    with SAVE_FILE.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def load_game() -> dict | None:
    if not SAVE_FILE.exists():
        return None
    try:
        with SAVE_FILE.open("r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return None