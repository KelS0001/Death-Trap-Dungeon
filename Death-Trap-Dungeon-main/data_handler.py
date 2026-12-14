import json
import os
import pandas as pd

# 1. Ensure required directories exist
os.makedirs("data", exist_ok=True)
os.makedirs("saves", exist_ok=True)

# 2. Default file templates (created automatically if missing)
DEFAULT_ROOMS = {
    "1": {
        "title": "The Mouth of the Labyrinth",
        "description": "You stand at the entrance of Baron Sukumvit's Deathtrap Dungeon.",
        "exits": {"north": "2"},
        "monsters": [],
        "events": [],
    }
}

DEFAULT_EVENTS = {
    "pit_trap": {
        "description": "The floor gives way beneath your feet!",
        "stamina_change": -2,
    }
}

DEFAULT_MONSTERS_CSV = """monster_id,name,skill,stamina,group_size,is_boss,special_rules,notes
1,First Orc,5,5,2,False,Fought alongside Second Orc,Pit trap corridor encounter
2,Second Orc,6,4,2,False,Fought alongside First Orc,Pit trap corridor encounter
3,Orc (Guard Variant),6,5,1,False,None,Side-tunnel guard encounter
4,First Goblin,5,4,2,False,Fought alongside Second Goblin,Early corridor ambush
5,Second Goblin,5,5,2,False,Fought alongside First Goblin,Early corridor ambush
6,Goblin (Side Passage),5,4,1,False,None,Branching western tunnel encounter
7,Guard Dog (1 of 3),5,4,3,False,Can be distracted with the bone from Ivy,Three dogs attack simultaneously at steps
8,Guard Dog (2 of 3),5,4,3,False,Can be distracted with the bone from Ivy,Three dogs attack simultaneously at steps
9,Guard Dog (3 of 3),5,4,3,False,Can be distracted with the bone from Ivy,Three dogs attack simultaneously at steps
10,First Flying Guardian,7,8,2,False,Fought simultaneously with Second Flying Guardian,Winged dungeon defenders
11,Second Flying Guardian,8,8,2,False,Fought simultaneously with First Flying Guardian,Winged dungeon defenders
12,Skeleton Warrior,8,6,1,False,Drops parchment clue about the Manticore,Guards upper dungeon passage
13,Skeleton (Crypt Variant),7,5,1,False,None,Triggered by disturbing alcove/coffin
14,Zombie,6,6,1,False,Slow; allows escape option in some sections,Undead chamber encounter
15,Giant Fly,7,8,1,False,Diving attack; evade check before melee,Side-path insect encounter
16,Giant Spider,7,8,1,False,Webs can reduce effective Skill if caught,Webbed cavern encounter
17,Giant Centipede,6,5,1,False,None,Ambush in dark tunnel
18,Giant Rat,5,4,3,False,Fought in a pack of three,Refuse pit encounter
19,Vampire Bat,6,5,1,False,Hard to hit in tight spaces,Narrow passage encounter
20,Rock Grub,6,6,1,False,Burrowing ambush; acid/bite hazard,Side-tunnel cavern hazard
21,Hobgoblin (1 of 2),7,7,2,False,Fought in pairs in guardrooms,Mid-dungeon patrol
22,Hobgoblin (2 of 2),7,6,2,False,Fought in pairs in guardrooms,Mid-dungeon patrol
23,Caveman,7,7,1,False,Uses heavy club; territorial,Subterranean cave side-path
24,Dwarf,8,7,1,False,May negotiate or fight depending on dialogue,Side-room encounter
25,Ogre,8,10,1,False,Can sometimes be bribed with gold/items,High-stamina brute
26,Doppelganger,8,8,1,False,Mimics player actions in trick chamber,Illusion room guardian
27,Imitator,8,8,1,False,Disguised as an inanimate object/chest until touched,Mimic-style trap monster
28,Medusa,8,7,1,False,Gaze causes instant death unless averted or reflected,Requires mirror/shield reflection
29,Minotaur,9,9,1,False,Compulsory fight on main labyrinth path,Guards key labyrinth junction
30,Mirror Demon,9,8,1,False,Defeated instantly by smashing the room mirrors,Mirror hall guardian
31,Shadow Demon,9,8,1,False,Vulnerable to light sources/magic items,Darkness chamber encounter
32,Stone Golem,9,11,1,False,High durability construct,Vault guardian
33,Ivy (Rival Contender),9,8,1,False,Carries a bone useful against the Guard Dogs,Fellow Trial of Champions entrant
34,Assassin (Rival Contender),9,7,1,False,Uses poison/ambush tactics,Fellow Trial of Champions entrant
35,Barbarian (Rival Contender),8,9,1,False,Aggressive melee fighter,Fellow Trial of Champions entrant
36,Giant Scorpion,10,10,1,False,Both pincers attack separately at Skill 10 each round,Deadly side-path arthropod
37,Cave Troll,10,11,1,False,Compulsory heavy melee battle,Deep cavern guardian
38,Iron Cyclops,10,10,1,False,One-eyed construct/giant,Lower vault guard
39,Throm (Barbarian Rival),10,12,1,False,Can act as temporary ally or compulsory rival fight,Strongest human Trial contender
40,Ninja,11,9,1,True,Compulsory endgame gauntlet encounter,Master martial artist near exit
41,Manticore,11,11,1,True,Fires tail spikes; shield/parchment clue helps survive,Penultimate boss guardian
42,Bloodbeast,12,10,1,True,Defeated after 2 wounds if player read the red book clue,Iconic cover boss of Deathtrap Dungeon
43,Pit Fiend,12,15,1,True,Can be bypassed completely with right gems/items + Luck test,Highest raw stats in the book
"""

DEFAULT_ITEMS_CSV = """item_id,name,type,effect,value
1,Broadsword,weapon,skill+0,0
2,Leather Armour,armour,stamina+0,0
3,Potion of Skill,potion,restore_skill,1
4,Potion of Strength,potion,restore_stamina,1
5,Potion of Fortune,potion,restore_luck_plus_1,1
6,Provision,food,stamina+4,10
7,Bone,key_item,distract_guard_dogs,0
8,Red Clue Book,clue,bloodbeast_weakness,0
"""

DEFAULT_LOOT_TABLES_CSV = """loot_id,monster_id,item_id,drop_chance,gold
1,1,6,0.5,2
2,12,8,1.0,0
3,33,7,1.0,5
"""

DEFAULT_SAVE_SLOT = {
    "player_name": "Challenger",
    "current_room": "1",
    "skill": 10,
    "initial_skill": 10,
    "stamina": 18,
    "initial_stamina": 18,
    "luck": 9,
    "initial_luck": 9,
    "gold": 0,
    "provisions": 10,
    "inventory": ["Broadsword", "Leather Armour"],
    "flags": {
        "bloodbeast_clue_read": False
    },
}


def _ensure_json(path: str, default_data: dict) -> None:
    if not os.path.exists(path):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(default_data, f, indent=4)


def _ensure_csv(path: str, default_csv_text: str) -> None:
    if not os.path.exists(path):
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(default_csv_text.strip() + "\n")


#Generate any missing files before reading
_ensure_json("data/rooms.json", DEFAULT_ROOMS)
_ensure_json("data/events.json", DEFAULT_EVENTS)
_ensure_csv("data/monsters.csv", DEFAULT_MONSTERS_CSV)
_ensure_csv("data/items.csv", DEFAULT_ITEMS_CSV)
_ensure_csv("data/lootTables.csv", DEFAULT_LOOT_TABLES_CSV)
_ensure_json("saves/saveSlot1.json", DEFAULT_SAVE_SLOT)

#Load Narrative & Map Data
with open("data/rooms.json", "r", encoding="utf-8") as f:
    roomsData = json.load(f)

with open("data/events.json", "r", encoding="utf-8") as f:
    eventData = json.load(f)

#Load Game Entities & Stats
monstersData = pd.read_csv(filepath_or_buffer="data/monsters.csv")
itemsData = pd.read_csv(filepath_or_buffer="data/items.csv")
lootTableData = pd.read_csv(filepath_or_buffer="data/lootTables.csv")

#Load Player State
with open("saves/saveSlot1.json", "r", encoding="utf-8") as f:
    saveSlot1 = json.load(f)


def save_game() -> None:
    """Call this from any script to write current player progress to disk."""
    with open("saves/saveSlot1.json", "w", encoding="utf-8") as f:
        json.dump(saveSlot1, f, indent=4)
