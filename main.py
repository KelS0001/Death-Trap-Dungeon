"""Playable Deathtrap Dungeon adaptation.

Run with: python main.py
This build uses the project's original room/map data and monster catalogue.
It implements exploration, combat, inventory, provisions, Luck tests and saves.
"""
from __future__ import annotations

import json
import os
import random
import re
from dataclasses import dataclass, field
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
from typing import Dict, List

from monsters import spawn_monsters, roll_2d6, test_luck
from data_handler import saveSlot1, save_game

BASE_DIR = Path(__file__).resolve().parent
WORLD_FILE = BASE_DIR / "all rooms.txt"
SAVE_FILE = BASE_DIR / "saves" / "saveSlot1.json"

@dataclass
class Room:
    title: str
    description: str
    exits: dict
    items: list = field(default_factory=list)

def load_world():
    """Load the authored room graph from all rooms.txt without duplicating it."""
    source = WORLD_FILE.read_text(encoding="utf-8")
    namespace = {"Room": Room}
    exec(compile(source, str(WORLD_FILE), "exec"), namespace)
    world = namespace["build_world"]()
    if not world or "start" not in world:
        raise RuntimeError("The room file must define a start room.")
    for key, room in world.items():
        for direction, destination in room.exits.items():
            if destination not in world:
                raise ValueError(f"Room {key!r} has an invalid {direction} exit: {destination!r}")
    return world

WORLD = load_world()

# Encounter placement is based on the room catalogue and the project's own room notes.
ENCOUNTERS = {
    "caveman_alcove": [23],
    "hobgoblin_guardroom": [21, 22],
    "flying_guardian_hall": [10, 11],
    "orc_guardhouse": [1, 2],
    "giant_fly_cavern": [15],
    "rock_grub_tunnel": [20],
    "mirror_demon_chamber": [30],
    "starving_rats_lair": [18],
    "two_goblins_crossing": [4, 5],
    "skeleton_warrior_crypt": [12],
    "two_cave_trolls_cavern": [37],
    "medusa_lair": [28],
    "scorpion_lair": [36],
    "minotaur_arena": [29],
    "troglodytes_river": [17, 18],
    "imitator_pearl_chamber": [27],
    "ivy_troll_woman_room": [33, 7, 8, 9],
    "pit_fiend_armory": [43],
    "ninja_chamber": [40],
    "bloodbeast_lair": [42],
    "manticore_hall": [41],
}
# Room-specific one-off hazards. These are original game rules, not book text.
HAZARDS = {
    "dead_barbarian_trap": ("A concealed mechanism snaps beneath your feet.", 2),
    "rolling_boulder_corridor": ("A boulder thunders through the passage.", 3),
    "chamber_of_dead": ("The chamber's curse overwhelms you.", 999),
    "trap_dead_end": ("A hidden blade-trap catches you.", 3),
}

def save():
    saveSlot1["current_room"] = current_room
    saveSlot1["inventory"] = inventory
    saveSlot1["flags"] = flags
    if "room_items" in globals(): saveSlot1["room_items"] = room_items
    if "visited" in globals(): saveSlot1["visited_rooms"] = list(visited)
    if "defeated_rooms" in globals(): saveSlot1["defeated_rooms"] = list(defeated_rooms)
    save_game()

def show_stats():
    print(f"\n{saveSlot1['player_name']} | Skill {saveSlot1['skill']}/{saveSlot1.get('initial_skill',10)}"
          f" | Stamina {saveSlot1['stamina']}/{saveSlot1.get('initial_stamina',18)}"
          f" | Luck {saveSlot1['luck']}/{saveSlot1.get('initial_luck',9)}"
          f" | Gold {saveSlot1.get('gold',0)} | Provisions {saveSlot1.get('provisions',0)}")

def describe_room():
    room = WORLD[current_room]
    print("\n" + "=" * 68)
    print(room.title.upper())
    print("-" * 68)
    print(room.description)
    if room.items:
        print("You can see:", ", ".join(room.items))
    exits = ", ".join(f"{d} ({WORLD[r].title})" for d, r in room.exits.items())
    print("Exits:", exits or "none")
    if current_room not in visited:
        visited.add(current_room)
        if current_room in HAZARDS:
            desc, damage = HAZARDS[current_room]
            print("\nHAZARD:", desc)
            if damage >= 999:
                saveSlot1["stamina"] = 0
            else:
                saveSlot1["stamina"] = max(0, saveSlot1["stamina"] - damage)
                print(f"You lose {damage} Stamina.")
            save()
        if current_room == "flying_guardian_hall":
            print("A winged sentinel guards this chamber. Search carefully before moving on.")
    show_stats()

def collect_item(name):
    room = WORLD[current_room]
    match = next((x for x in room.items if x.lower() == name.lower()), None)
    if not match:
        print("There is no such item here.")
        return
    room.items.remove(match)
    room_items[current_room] = list(room.items)
    inventory.append(match)
    print(f"Taken: {match}.")
    save()

def use_item(name):
    item = next((x for x in inventory if x.lower() == name.lower()), None)
    if not item:
        print("You do not have that item.")
        return
    low = item.lower()
    if low in ("provision", "provisions"):
        if saveSlot1.get("provisions", 0) <= 0:
            print("You have no provisions left.")
            return
        saveSlot1["provisions"] -= 1
        saveSlot1["stamina"] = min(saveSlot1.get("initial_stamina",18), saveSlot1["stamina"] + 4)
        print("You eat a provision and recover 4 Stamina.")
    elif low in ("potion", "potion of strength"):
        saveSlot1["stamina"] = min(saveSlot1.get("initial_stamina",18), saveSlot1["stamina"] + 4)
        inventory.remove(item)
        print("The potion restores 4 Stamina.")
    elif low == "potion of skill":
        saveSlot1["skill"] = saveSlot1.get("initial_skill",10)
        inventory.remove(item)
        print("Your Skill is restored.")
    elif low == "potion of fortune":
        saveSlot1["luck"] = min(saveSlot1.get("initial_luck",9), saveSlot1["luck"] + 1)
        inventory.remove(item)
        print("Your Luck increases by 1.")
    else:
        print("That item has no direct use right now.")
    save()

def fight(ids):
    monsters = spawn_monsters(target=ids)
    if not monsters:
        return True
    print("\nENCOUNTER!")
    while any(m.is_alive for m in monsters) and saveSlot1["stamina"] > 0:
        alive = [m for m in monsters if m.is_alive]
        target = alive[0]
        print(f"\n{target.name}: Skill {target.skill}, Stamina {target.stamina}")
        choice = input("[A]ttack, use [L]uck on your next blow, or [R]un? ").strip().lower()
        if choice in ("r", "run"):
            if random.random() < 0.5:
                print("You escape, but lose 1 Stamina in the scramble.")
                saveSlot1["stamina"] = max(0, saveSlot1["stamina"] - 1)
                save()
                return True
            print("You fail to escape!")
        elif choice in ("l", "luck"):
            # A normal attack round followed by a Luck test only if you win/lose the round.
            result = resolve_round(target, use_luck=True)
            report_round(result)
        else:
            result = resolve_round(target, use_luck=False)
            report_round(result)
        if target.is_alive:
            print(f"{target.name} remains standing (Stamina {target.stamina}).")
        else:
            print(f"{target.name} is defeated.")
    if any(mid == 12 for mid in ids) and "Red Clue Book" not in inventory:
        inventory.append("Red Clue Book")
        print("You discover a Red Clue Book among the Skeleton Warrior's belongings.")
        save()
    if saveSlot1["stamina"] <= 0:
        print("\nYour strength fails. The dungeon claims another challenger.")
        save()
        return False
    return True

def resolve_round(monster, use_luck=False):
    # Local resolver avoids sharing a monster's mutable state between rooms.
    from monsters import resolve_attack_round
    result = resolve_attack_round(monster, use_luck=use_luck,
        bloodbeast_clue_read=flags.get("bloodbeast_clue_read", False),
        bloodbeast_wounds_taken=flags.get("bloodbeast_wounds_taken", 0))
    if monster.monster_id == 42 and result["outcome"] == "player_hit":
        flags["bloodbeast_wounds_taken"] = flags.get("bloodbeast_wounds_taken", 0) + 1
    return result

def report_round(result):
    print(f"Attack totals — you: {result['player_attack']} | foe: {result['monster_attack']}")
    if result["outcome"] == "player_hit":
        print(f"You strike for {result['damage_to_monster']} damage.")
        if result.get("special_triggered"):
            print(result["special_triggered"])
    elif result["outcome"] == "monster_hit":
        print(f"You take {result['damage_to_player']} damage.")
    else:
        print("The attacks clash; neither side is hurt.")
    if result.get("luck_success") is not None:
        print("Luck test:", "success" if result["luck_success"] else "failure")
    save()

def move(direction):
    global current_room
    exits = WORLD[current_room].exits
    if direction not in exits:
        print("You cannot travel that way. Available:", ", ".join(exits))
        return
    current_room = exits[direction]
    if current_room in ENCOUNTERS and current_room not in defeated_rooms:
        if not fight(ENCOUNTERS[current_room]):
            return
        defeated_rooms.add(current_room)
    describe_room()
    save()

def victory_check():
    if current_room != "gnome_trialmaster_exit":
        return False
    required = {"sapphire", "emerald", "diamond"}
    carried = {x.lower() for x in inventory}
    missing = required - carried
    if missing:
        print("The Trialmaster bars the way. Required treasures still missing:", ", ".join(sorted(missing)))
        return False
    print("\nTHE EXIT OPENS!")
    print("You have survived the dungeon and earned your freedom. Victory!")
    saveSlot1["won"] = True
    save()
    return True

def help_text():
    print("""
Commands:
  north/south/east/west/up/down  Move through a connected passage
  look                           Re-read the current room
  take <item>                    Pick up an item in this room
  inventory                      List carried items
  use <item>                      Use a potion or provision
  read <item>                     Read a clue book
  stats                          Show your current attributes
  luck                           Test your Luck (2d6 against current Luck)
  save                           Save your progress
  help                           Show this help
  quit                           Save and leave
""".strip())

def run():
    global current_room, inventory, flags, visited, defeated_rooms, room_items
    print("\n" + "=" * 68)
    print("DEATHTRAP DUNGEON — THE TRIAL")
    print("A playable, original-text adaptation using this project's dungeon map.")
    print("=" * 68)
    saved_name = saveSlot1.get("player_name", "Challenger")
    name = input(f"Challenger name [{saved_name}]: ").strip()
    if name:
        saveSlot1["player_name"] = name
    current_room = saveSlot1.get("current_room", "start")
    if current_room not in WORLD:
        current_room = "start"
        saveSlot1["current_room"] = current_room
    inventory = list(saveSlot1.get("inventory", ["Broadsword", "Leather Armour"]))
    flags = dict(saveSlot1.get("flags", {}))
    visited = set(saveSlot1.get("visited_rooms", []))
    defeated_rooms = set(saveSlot1.get("defeated_rooms", []))
    room_items = dict(saveSlot1.get("room_items", {}))
    for room_id, saved_items in room_items.items():
        if room_id in WORLD: WORLD[room_id].items = list(saved_items)
    # Keep these sets in the same save object through the helper below.
    saveSlot1["visited_rooms"] = list(visited)
    saveSlot1["defeated_rooms"] = list(defeated_rooms)
    for room_id, room in WORLD.items(): room_items.setdefault(room_id, list(room.items))
    describe_room()
    help_text()
    while saveSlot1.get("stamina", 0) > 0 and not saveSlot1.get("won", False):
        if victory_check():
            break
        try:
            command = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nLeaving the dungeon...")
            break
        if not command:
            continue
        parts = command.split(maxsplit=1)
        verb = parts[0].lower()
        arg = parts[1] if len(parts) > 1 else ""
        if verb in WORLD[current_room].exits:
            move(verb)
        elif verb in ("look", "l"):
            describe_room()
        elif verb == "take" and arg:
            collect_item(arg)
        elif verb in ("inventory", "i"):
            print("Inventory:", ", ".join(inventory) if inventory else "empty")
        elif verb == "use" and arg:
            use_item(arg)
        elif verb == "read" and arg.lower() in ("red clue book", "book"):
            if any(x.lower() == "red clue book" for x in inventory):
                flags["bloodbeast_clue_read"] = True
                print("You study the book's warning and learn the Bloodbeast's weakness.")
                save()
            else:
                print("You have no such book.")
        elif verb in ("stats", "status"):
            show_stats()
        elif verb == "luck":
            if test_luck():
                print("Fortune favours you.")
            else:
                print("Bad luck!")
        elif verb == "save":
            save()
            print("Progress saved.")
        elif verb == "help":
            help_text()
        elif verb in ("quit", "exit"):
            save()
            print("Progress saved. Farewell, challenger.")
            break
        else:
            print("Unknown command. Type 'help'.")
        saveSlot1["visited_rooms"] = list(visited)
        saveSlot1["defeated_rooms"] = list(defeated_rooms)
        save()
    if saveSlot1.get("stamina", 0) <= 0:
        print("GAME OVER — your Stamina has fallen to zero.")
    elif saveSlot1.get("won"):
        print("Congratulations. Your victory is saved.")

if __name__ == "__main__":
    run()
