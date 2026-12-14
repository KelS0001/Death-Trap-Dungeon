"""
Deathtrap Dungeon — Map + Adventure Terminal
The illustrated map is the world view; the lower panel is the command-driven
Fighting Fantasy-style adventure interface.
"""
from __future__ import annotations
import csv, json, math, os, random, sys
from pathlib import Path
import pygame

BASE = Path(__file__).resolve().parent
MAP_FILE = BASE / "dungeon_map.webp"
if not MAP_FILE.exists():
    MAP_FILE = BASE / "dungeon_map.jpeg"
MAP_DATA_FILE = BASE / "map_data.json"
WORLD_FILE = BASE / "world_data.json"
SAVE_FILE = BASE / "saves" / "saveSlot1.json"
MONSTERS_FILE = BASE / "data" / "monsters.csv"

with MAP_DATA_FILE.open(encoding="utf-8") as f:
    MAP_DATA = json.load(f)
PATHS = {k: tuple(v) for k, v in MAP_DATA["nodes"].items()}
LINKS = [tuple(x) for x in MAP_DATA["links"]]
GRAPH = {k: [] for k in PATHS}
for a, b in LINKS:
    if b not in GRAPH[a]: GRAPH[a].append(b)
    if a not in GRAPH[b]: GRAPH[b].append(a)
with WORLD_FILE.open(encoding="utf-8") as f:
    WORLD = json.load(f)
with MONSTERS_FILE.open(encoding="utf-8-sig", newline="", errors="replace") as f:
    MONSTERS = list(csv.DictReader(f))

DEFAULT_SAVE = {
    "player_name": "Challenger", "current_room": "1",
    "skill": 10, "initial_skill": 10, "stamina": 18,
    "initial_stamina": 18, "luck": 9, "initial_luck": 9,
    "gold": 0, "provisions": 10, "inventory": ["Broadsword", "Leather Armour"],
    "flags": {"bloodbeast_clue_read": False}
}
def load_save():
    SAVE_FILE.parent.mkdir(parents=True, exist_ok=True)
    if SAVE_FILE.exists():
        try:
            data = json.loads(SAVE_FILE.read_text(encoding="utf-8"))
            for k, v in DEFAULT_SAVE.items(): data.setdefault(k, v.copy() if isinstance(v, (dict,list)) else v)
        except (OSError, ValueError):
            data = DEFAULT_SAVE.copy()
    else:
        data = DEFAULT_SAVE.copy()
    data.setdefault("current_map_node", "start")
    data.setdefault("visited_rooms", [])
    data.setdefault("collected_by_room", {})
    data.setdefault("defeated_rooms", [])
    data.setdefault("inserted_gems", [])
    data.setdefault("flags", {})
    return data
SAVE = load_save()
def save_game():
    SAVE_FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp = SAVE_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(SAVE, indent=2), encoding="utf-8")
    tmp.replace(SAVE_FILE)

# Encounters are based on the repository's room catalogue. The map remains
# authoritative for physical connectivity; this table controls encounters.
ENCOUNTERS = {
    "hobgoblin_guardroom": ["Hobgoblin (1 of 2)", "Hobgoblin (2 of 2)"],
    "orc_guardhouse": ["First Orc", "Second Orc"],
    "flying_guardian_hall": ["Flying Guardian"],
    "giant_fly_cavern": ["Giant Fly"],
    "rock_grub_tunnel": ["Rock Grub"],
    "mirror_demon_chamber": ["Mirror Demon"],
    "starving_rats_lair": ["Starving Rats"],
    "two_goblins_crossing": ["First Goblin", "Second Goblin"],
    "skeleton_warrior_crypt": ["Skeleton Warrior"],
    "rolling_boulder_corridor": [],
    "throm_barbarian_hall": ["Throm the Barbarian"],
    "two_cave_trolls_cavern": ["First Cave Troll", "Second Cave Troll"],
    "scorpion_lair": ["Scorpion"],
    "minotaur_arena": ["Minotaur"],
    "medusa_lair": ["Medusa"],
    "troglodytes_river": ["Troglodyte"],
    "ivy_troll_woman_room": ["Ivy-Troll Woman", "Guard Dog"],
    "pit_fiend_armory": ["Pit Fiend"],
    "ninja_chamber": ["Ninja"],
    "bloodbeast_lair": ["Bloodbeast"],
    "manticore_hall": ["Manticore"],
    "trap_dead_end": [],
    "chamber_of_dead": [],
}
def monster_template(name):
    exact = next((m for m in MONSTERS if m["name"].casefold() == name.casefold()), None)
    if exact is None:
        exact = next((m for m in MONSTERS if name.casefold() in m["name"].casefold()), None)
    if exact is None:
        # Sensible fallback for a room whose label differs from the CSV label.
        exact = next((m for m in MONSTERS if any(t in m["name"].casefold() for t in name.casefold().split() if len(t)>3)), None)
    if exact:
        return {"name": exact["name"], "skill": int(float(exact["skill"])),
                "stamina": int(float(exact["stamina"])),
                "max_stamina": int(float(exact["stamina"]))}
    return {"name": name, "skill": 6, "stamina": 6, "max_stamina": 6}

def room_label(key):
    return WORLD.get(key, {}).get("title", key.replace("_", " ").title())
def directions_from(node):
    x, y = PATHS[node]
    out = []
    for dest in GRAPH[node]:
        nx, ny = PATHS[dest]
        dx, dy = nx-x, ny-y
        if abs(dx) >= abs(dy): d = "east" if dx > 0 else "west"
        else: d = "south" if dy > 0 else "north"
        out.append((d, dest))
    return out

def roll2d6(): return random.randint(1,6) + random.randint(1,6)
def use_luck():
    if SAVE["luck"] <= 0: return False, None
    roll = roll2d6()
    success = roll <= SAVE["luck"]
    SAVE["luck"] -= 1
    return success, roll

def normalize_item(s): return str(s).strip().casefold()
def add_item(item):
    if normalize_item(item) not in {normalize_item(x) for x in SAVE["inventory"]}:
        SAVE["inventory"].append(item)
    else:
        SAVE["inventory"].append(item)
def has_item(item):
    return any(normalize_item(item) == normalize_item(x) for x in SAVE["inventory"])
def current_room(): return WORLD.get(SAVE["current_map_node"], {})
def room_items():
    key = SAVE["current_map_node"]
    found = current_room().get("items", [])
    collected = SAVE["collected_by_room"].get(key, [])
    return [x for x in found if normalize_item(x) not in {normalize_item(y) for y in collected}]

def nearest_direction_matches(direction):
    return [dest for d, dest in directions_from(SAVE["current_map_node"]) if d == direction]
def move_to(dest, messages):
    src = SAVE["current_map_node"]
    if dest not in GRAPH[src]:
        messages.append("There is no corridor connecting those places.")
        return
    SAVE["current_map_node"] = dest
    messages.append(f"You move to {room_label(dest)}.")
    on_enter(messages)
    save_game()

def on_enter(messages):
    node = SAVE["current_map_node"]
    room = current_room()
    messages.append(room.get("description", "The passage is silent."))
    if node not in SAVE["visited_rooms"]:
        SAVE["visited_rooms"].append(node)
        if node in ("chamber_of_dead",):
            SAVE["stamina"] = 0
            messages.append("DEATH! The chamber's deadly trap claims you.")
        elif node == "trap_dead_end":
            SAVE["stamina"] = max(0, SAVE["stamina"] - 4)
            messages.append("A hidden trap snaps shut! You lose 4 Stamina.")
        elif node == "rolling_boulder_corridor":
            if random.random() < 0.65:
                SAVE["stamina"] = max(0, SAVE["stamina"] - 3)
                messages.append("A boulder thunders down the passage. You are struck for 3 Stamina.")
            else: messages.append("You dive aside as a boulder crashes past.")
        elif node == "hidden_trap_potion":
            if random.random() < 0.5:
                SAVE["stamina"] = max(0, SAVE["stamina"] - 2)
                messages.append("You trigger a concealed floor trap and lose 2 Stamina.")
        elif node == "stalactites_tunnel":
            if random.random() < 0.5:
                SAVE["stamina"] = max(0, SAVE["stamina"] - 2)
                messages.append("Falling stalactites cut you for 2 Stamina.")
        elif node not in SAVE["defeated_rooms"] and ENCOUNTERS.get(node):
            names = ENCOUNTERS[node]
            SAVE["active_encounter"] = [monster_template(n) for n in names]
            messages.append("ENCOUNTER! " + ", ".join(m["name"] for m in SAVE["active_encounter"]))
            messages.append("Type ATTACK to fight, or FLEE to retreat.")
        if node == "blue_light_spirit":
            messages.append("A blue spirit whispers a poem. Type READ to study the message.")
        if node == "gnome_trialmaster_exit":
            messages.append("The Gnome Trialmaster blocks the exit. The door requires SAPPHIRE, EMERALD and DIAMOND.")
    if SAVE["stamina"] <= 0:
        SAVE["dead"] = True
        messages.append("YOUR ADVENTURE HAS ENDED. Type RESTART to begin again.")
    save_game()

def combat_round(messages, lucky=False):
    encounter = SAVE.get("active_encounter", [])
    if not encounter:
        messages.append("There is nothing here to fight.")
        return
    monster = encounter[0]
    pr, mr = roll2d6(), roll2d6()
    pa, ma = pr + SAVE["skill"], mr + monster["skill"]
    messages.append(f"You roll {pr} + Skill {SAVE['skill']} = {pa}; {monster['name']} rolls {mr} + Skill {monster['skill']} = {ma}.")
    if pa > ma:
        damage = 2
        if lucky:
            ok, lr = use_luck()
            damage = 4 if ok else 1
            messages.append(f"Luck test: {lr if lr is not None else 'unavailable'} — {'lucky' if ok else 'unlucky'}.")
        monster["stamina"] = max(0, monster["stamina"] - damage)
        messages.append(f"You hit {monster['name']} for {damage}. Enemy Stamina: {monster['stamina']}.")
    elif ma > pa:
        damage = 2
        if lucky:
            ok, lr = use_luck()
            damage = 1 if ok else 3
            messages.append(f"Luck test: {lr if lr is not None else 'unavailable'} — {'lucky' if ok else 'unlucky'}.")
        SAVE["stamina"] = max(0, SAVE["stamina"] - damage)
        messages.append(f"{monster['name']} hits you for {damage}. Your Stamina: {SAVE['stamina']}.")
    else:
        messages.append("The attack scores are equal. Neither side causes damage.")
    if monster["stamina"] <= 0:
        messages.append(f"{monster['name']} is defeated.")
        encounter.pop(0)
        if not encounter:
            SAVE["active_encounter"] = []
            SAVE["defeated_rooms"].append(SAVE["current_map_node"])
            messages.append("The room is clear.")
    if SAVE["stamina"] <= 0:
        SAVE["dead"] = True
        messages.append("You have been defeated. Type RESTART.")
    save_game()

def process_command(raw, messages):
    cmd = raw.strip()
    if not cmd: return
    low = cmd.casefold()
    parts = low.split()
    word = parts[0]
    node = SAVE["current_map_node"]
    if SAVE.get("dead") and word not in ("restart","stats","inventory","help","quit","exit"):
        messages.append("You are dead. Type RESTART.")
        return
    if SAVE.get("active_encounter") and word not in ("attack","fight","luck","flee","inventory","stats","look","help","quit","exit","save"):
        messages.append("You are fighting! Use ATTACK, LUCK, or FLEE.")
        return
    if word in ("help","?"):
        messages.extend(["COMMANDS: N/S/E/W, GO <place>, LOOK, MAP, TAKE <item>,",
          "INVENTORY, STATS, ATTACK, LUCK, FLEE, USE <item>, EAT, READ,",
          "UNLOCK, SAVE, RESTART, CLEAR, QUIT."])
    elif word in ("n","north","s","south","e","east","w","west"):
        direction={"n":"north","s":"south","e":"east","w":"west"}.get(word,word)
        matches=nearest_direction_matches(direction)
        if len(matches)==1: move_to(matches[0],messages)
        elif matches:
            messages.append("Several corridors lead that way: " + ", ".join(room_label(x) for x in matches))
            messages.append("Use GO <room name>.")
        else: messages.append("No corridor leads " + direction + ".")
    elif word=="go":
        query=" ".join(parts[1:]).replace(" ","_")
        matches=[x for x in GRAPH[node] if query in x.casefold() or query in room_label(x).casefold().replace(" ","_")]
        if len(matches)==1: move_to(matches[0],messages)
        elif matches: messages.append("Ambiguous destination: "+", ".join(room_label(x) for x in matches))
        else: messages.append("That place is not directly connected to this position.")
    elif word=="look":
        room=current_room()
        messages.append(room.get("description","Nothing unusual catches your eye."))
        messages.append("Exits: "+(", ".join(f"{d.upper()} -> {room_label(x)}" for d,x in directions_from(node)) or "none"))
        items=room_items()
        if items: messages.append("Visible items: "+", ".join(items))
        if SAVE.get("active_encounter"): messages.append("Threats: "+", ".join(x["name"] for x in SAVE["active_encounter"]))
    elif word=="map":
        messages.append(f"Map position: {room_label(node)}. Visited {len(SAVE['visited_rooms'])}/{len(WORLD)} locations.")
    elif word=="take":
        query=" ".join(parts[1:])
        items=room_items()
        found=next((x for x in items if query in normalize_item(x)),None)
        if found:
            add_item(found)
            SAVE["collected_by_room"].setdefault(node,[]).append(found)
            messages.append("Taken: "+found+".")
            save_game()
        else: messages.append("There is no matching item here.")
    elif word in ("inventory","i"):
        messages.append("Inventory: "+(", ".join(SAVE["inventory"]) if SAVE["inventory"] else "empty"))
        messages.append(f"Gold: {SAVE['gold']} | Provisions: {SAVE['provisions']}")
    elif word in ("stats","status"):
        messages.append(f"SKILL {SAVE['skill']}  STAMINA {SAVE['stamina']}/{SAVE.get('initial_stamina',18)}  LUCK {SAVE['luck']}  GOLD {SAVE['gold']}")
    elif word in ("attack","fight"):
        combat_round(messages)
    elif word=="luck":
        combat_round(messages, lucky=True)
    elif word=="flee":
        exits=directions_from(node)
        if exits:
            dest=next((x for d,x in exits if d in ("south","west")), exits[0][1])
            SAVE["active_encounter"]=[]
            messages.append("You retreat from the fight.")
            move_to(dest,messages)
        else: messages.append("There is nowhere to flee.")
    elif word=="use":
        item=" ".join(parts[1:])
        if "potion" in item and any("potion" in normalize_item(x) for x in SAVE["inventory"]):
            potion=next(x for x in SAVE["inventory"] if "potion" in normalize_item(x))
            SAVE["inventory"].remove(potion)
            restored=min(4,SAVE.get("initial_stamina",18)-SAVE["stamina"])
            SAVE["stamina"]+=restored
            messages.append(f"You drink the potion and recover {restored} Stamina.")
        elif "ring" in item and has_item("ring of wishes"):
            messages.append("The ring glimmers. Its magic is not yet defined in this adaptation.")
        else: messages.append("You cannot use that item here.")
        save_game()
    elif word=="eat":
        if SAVE["provisions"]>0:
            SAVE["provisions"]-=1
            restored=min(4,SAVE.get("initial_stamina",18)-SAVE["stamina"])
            SAVE["stamina"]+=restored
            messages.append(f"You eat a provision and recover {restored} Stamina.")
        else: messages.append("You have no provisions left.")
        save_game()
    elif word=="read":
        if node=="blue_light_spirit":
            SAVE["flags"]["blue_spirit_poem_read"]=True
            messages.append("The spirit's poem hints that the path ahead is full of false appearances.")
        elif node=="the_message_corridor":
            messages.append("An inscription warns: trust no treasure that watches you.")
        elif has_item("scroll"):
            messages.append("The scroll contains a warning about the Trialmaster's three gems.")
        else: messages.append("There is nothing here that you can read.")
        save_game()
    elif word=="unlock":
        if node!="gnome_trialmaster_exit":
            messages.append("There is no final door here.")
        else:
            required={"sapphire","emerald","diamond"}
            inv={normalize_item(x) for x in SAVE["inventory"]}
            inserted=set(SAVE["inserted_gems"])
            for gem in required:
                if gem in inv: SAVE["inventory"].remove(gem); inserted.add(gem)
            SAVE["inserted_gems"]=sorted(inserted)
            missing=required-inserted
            if not missing:
                SAVE["won"]=True
                messages.append("The three gems ignite. The Gnome Trialmaster opens the exit. YOU HAVE WON!")
            else: messages.append("The door remains sealed. Missing: "+", ".join(sorted(missing)))
            save_game()
    elif word=="save":
        save_game(); messages.append("Game saved.")
    elif word=="restart":
        if SAVE_FILE.exists(): SAVE_FILE.unlink()
        fresh=load_save()
        SAVE.clear(); SAVE.update(fresh)
        messages.append("A new trial begins.")
        on_enter(messages)
    elif word=="clear": messages.clear()
    elif word in ("quit","exit"): pygame.event.post(pygame.event.Event(pygame.QUIT))
    else: messages.append("Unknown command. Type HELP.")

def start_adventure():
    pygame.init()
    pygame.display.set_caption("Deathtrap Dungeon — Map & Adventure Terminal")
    screen=pygame.display.set_mode((1180,1000),pygame.RESIZABLE)
    clock=pygame.time.Clock()
    map_image=pygame.image.load(str(MAP_FILE)).convert()
    fonts={
        "title":pygame.font.SysFont("consolas",24,bold=True),
        "normal":pygame.font.SysFont("consolas",17),
        "small":pygame.font.SysFont("consolas",14),
        "input":pygame.font.SysFont("consolas",19,bold=True)
    }
    BLACK=(10,12,12); PANEL=(19,24,22); GREEN=(96,240,151); WHITE=(225,231,226)
    MUTED=(145,160,149); RED=(255,65,65); GOLD=(240,196,94); CYAN=(93,207,224)
    command=""
    history=[
        "DEATHTRAP DUNGEON // ADVENTURE TERMINAL",
        "The dungeon map is your world. Commands control your adventure.",
        "Type HELP to see commands. Type LOOK to inspect this location."
    ]
    if SAVE["current_map_node"] not in PATHS: SAVE["current_map_node"]="start"
    if not SAVE["visited_rooms"]:
        history.append("Your trial begins at the Dungeon Entrance.")
        on_enter(history)
    else:
        history.append("Saved expedition restored at "+room_label(SAVE["current_map_node"])+".")
    scroll=0
    running=True
    while running:
        w,h=screen.get_size()
        screen.fill(BLACK)
        top_h=max(350,int(h*0.65))
        header=fonts["title"].render("DEATHTRAP DUNGEON",True,GREEN)
        screen.blit(header,(18,10))
        stats=f"SKILL {SAVE['skill']}   STAMINA {SAVE['stamina']}   LUCK {SAVE['luck']}   GOLD {SAVE['gold']}"
        screen.blit(fonts["small"].render(stats,True,GOLD),(w-430,18))
        map_rect=pygame.Rect(12,48,w-24,top_h-58)
        ratio=min(map_rect.width/map_image.get_width(),map_rect.height/map_image.get_height())
        mw,mh=max(1,int(map_image.get_width()*ratio)),max(1,int(map_image.get_height()*ratio))
        scaled=pygame.transform.smoothscale(map_image,(mw,mh))
        mx=map_rect.centerx-mw//2; my=map_rect.centery-mh//2
        screen.set_clip(map_rect); screen.blit(scaled,(mx,my))
        px,py=PATHS[SAVE["current_map_node"]]
        dot=(int(mx+px*ratio),int(my+py*ratio))
        # subtle location halo and clear red player marker
        pygame.draw.circle(screen,(255,255,255),dot,12,2)
        pygame.draw.circle(screen,(35,10,10),dot,9)
        pygame.draw.circle(screen,RED,dot,6)
        screen.set_clip(None)
        pygame.draw.rect(screen,(70,105,79),map_rect,1)
        loc=room_label(SAVE["current_map_node"])
        screen.blit(fonts["small"].render("CURRENT LOCATION: "+loc.upper(),True,CYAN),(22,top_h-25))
        # terminal panel
        panel_y=top_h
        pygame.draw.rect(screen,PANEL,(0,panel_y,w,h-panel_y))
        pygame.draw.line(screen,GREEN,(0,panel_y),(w,panel_y),2)
        screen.blit(fonts["normal"].render("COMMAND TERMINAL  //  HELP FOR COMMANDS",True,GREEN),(18,panel_y+10))
        if SAVE.get("active_encounter"):
            threats=", ".join(m["name"]+f" ({m['stamina']} ST)" for m in SAVE["active_encounter"])
            screen.blit(fonts["small"].render("COMBAT: "+threats,True,RED),(18,panel_y+34))
            line_start=panel_y+58
        else: line_start=panel_y+38
        visible=max(3,(h-(line_start+48))//22)
        lines=history[max(0,len(history)-visible-scroll):len(history)-scroll if scroll else len(history)]
        for i,line in enumerate(lines[-visible:]):
            color=GOLD if line.startswith(">") else WHITE
            screen.blit(fonts["small"].render(line[:max(20,(w-36)//8)],True,color),(18,line_start+i*22))
        input_y=h-38
        pygame.draw.rect(screen,(5,8,7),(10,input_y-5,w-20,30))
        screen.blit(fonts["input"].render("> "+command+"_",True,GREEN),(18,input_y))
        pygame.display.flip()
        dt=clock.tick(60)
        for event in pygame.event.get():
            if event.type==pygame.QUIT: running=False
            elif event.type==pygame.VIDEORESIZE:
                screen=pygame.display.set_mode(event.size,pygame.RESIZABLE)
            elif event.type==pygame.MOUSEWHEEL:
                scroll=max(0,min(max(0,len(history)-4),scroll+event.y))
            elif event.type==pygame.KEYDOWN:
                if event.key==pygame.K_RETURN:
                    entered=command.strip()
                    if entered:
                        history.append("> "+entered)
                        process_command(entered,history)
                        if len(history)>250: history=history[-250:]
                    command=""; scroll=0
                elif event.key==pygame.K_BACKSPACE: command=command[:-1]
                elif event.key==pygame.K_ESCAPE: running=False
                elif event.key==pygame.K_UP:
                    # Up recalls the most recent command-like line.
                    prior=next((x[2:] for x in reversed(history) if x.startswith("> ")),None)
                    if prior: command=prior
                elif event.unicode and event.unicode.isprintable(): command+=event.unicode
    save_game()
    pygame.quit()

if __name__=="__main__":
    start_adventure()
