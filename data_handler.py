"""Project data and save-file handling (standard library only)."""
import csv
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
SAVE_DIR = BASE_DIR / "saves"
DATA_DIR.mkdir(exist_ok=True)
SAVE_DIR.mkdir(exist_ok=True)

def _read_json(path, default):
    if not path.exists():
        path.write_text(json.dumps(default, indent=4), encoding="utf-8")
    return json.loads(path.read_text(encoding="utf-8"))

def _read_csv(path, default_text):
    if not path.exists():
        path.write_text(default_text.strip() + "\n", encoding="utf-8")
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))

DEFAULT_ROOMS = {
    "1": {"title": "The Mouth of the Labyrinth",
          "description": "You stand at the entrance of the dungeon.",
          "exits": {"north": "2"}, "monsters": [], "events": []}
}
DEFAULT_EVENTS = {"pit_trap": {"description": "The floor gives way beneath your feet!", "stamina_change": -2}}
DEFAULT_SAVE_SLOT = {
    "player_name": "Challenger", "current_room": "start",
    "skill": 10, "initial_skill": 10, "stamina": 18, "initial_stamina": 18,
    "luck": 9, "initial_luck": 9, "gold": 0, "provisions": 10,
    "inventory": ["Broadsword", "Leather Armour"],
    "flags": {"bloodbeast_clue_read": False}
}
# Preserve the project's full CSV catalog as stored in the repository.
def _load_catalog(filename):
    path = DATA_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"Missing {path.name}; restore it from the project data folder.")
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))

roomsData = _read_json(DATA_DIR / "rooms.json", DEFAULT_ROOMS)
eventData = _read_json(DATA_DIR / "events.json", DEFAULT_EVENTS)
monstersData = _load_catalog("monsters.csv")
itemsData = _load_catalog("items.csv")
lootTableData = _load_catalog("lootTables.csv")
saveSlot1 = _read_json(SAVE_DIR / "saveSlot1.json", DEFAULT_SAVE_SLOT)

def save_game():
    path = SAVE_DIR / "saveSlot1.json"
    path.write_text(json.dumps(saveSlot1, indent=4), encoding="utf-8")
