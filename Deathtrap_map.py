import pygame
import sys
import os

pygame.init()

WIDTH = 850
HEIGHT = 950

screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
pygame.display.set_caption("Deathtrap Dungeon - Explorer")

BLACK = (12, 12, 12)
GREEN = (0, 255, 100)
WHITE = (240, 240, 240)
DARK_GREY = (25, 25, 25)
RED = (255, 35, 35)

font = pygame.font.SysFont("consolas", 18)
title_font = pygame.font.SysFont("consolas", 24, bold=True)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MAP_PATH = os.path.join(BASE_DIR, "dungeon_map.jpeg")

try:
    dungeon = pygame.image.load(MAP_PATH).convert()
except pygame.error as error:
    print("Could not load dungeon_map.jpeg:", error)
    pygame.quit()
    sys.exit()

PATHS = {
    "start":       (342, 1265),
    "bottom_hall": (342, 1222),
    "iron_bell":   (165, 1222),
    "Hobgoblins_corridor":   (200, 1160),
    "lower_west":  (250, 1160),
    "lower_up":    (250, 1080),
    "lower_east":  (350, 1080),
    "right_down":  (610, 1080),
    "right_turn":  (610, 950),
    "ruby_hall":   (350, 950),
    "ruby_turn":   (350, 900),
    "east_hall":   (610, 900),
    "skeleton_turn": (610, 800),
    "middle_hall": (350, 800),
    "middle_turn": (350, 740),
    "west_hall":   (165, 740),
    "west_turn":   (165, 690),
    "upper_west":  (350, 690),
    "upper_turn":  (350, 640),
    "upper_east":  (520, 640),
    "east_up":     (520, 550),
    "centre_hall": (300, 550),
    "centre_up":   (300, 490),
    "top_east":    (550, 490),
    "top_up":      (550, 300),
    "top_west":    (380, 300),
    "north_hall":  (380, 180),
    "north_west":  (250, 180),
    "north_exit":  (250, 120),
    "giant_sporeball": (494, 1222),
    "caveman_corner": (275,1222),
}

CONNECTIONS = [
    ("start", "passageway"),
    ("start", "tunnel"),
    ("start", "caveman_alcove"),
    ("passageway", "underpass"),
    ("tunnel", "cellar"),
    ("underpass", "iron_bell_passage"),
    ("cellar", "giant_sporeball_corridor"),
    ("caveman_alcove", "iron_bell_passage"),
    ("caveman_alcove", "flying_guardian_hall"),
    ("iron_bell_passage", "hobgoblin_guardroom"),
    ("hobgoblin_guardroom", "wooden_poles_chamber"),
    ("wooden_poles_chamber", "flying_guardian_hall"),
    ("giant_sporeball_corridor", "heat_bamboo_passage"),
    ("giant_sporeball_corridor", "pit_rope_alcove"),
    ("heat_bamboo_passage", "orc_guardhouse"),
    ("orc_guardhouse", "dead_barbarian_trap"),
    ("orc_guardhouse", "giant_fly_cavern"),
    ("dead_barbarian_trap", "flying_guardian_hall"),
    ("flying_guardian_hall", "ring_of_wishes_niche"),
    ("flying_guardian_hall", "blue_light_spirit"),
    ("blue_light_spirit", "giant_fly_cavern"),
    ("blue_light_spirit", "rock_grub_tunnel"),
    ("giant_fly_cavern", "ruby_orb_pit"),
    ("rock_grub_tunnel", "mirror_dead_end"),
    ("rock_grub_tunnel", "mirror_demon_chamber"),
    ("mirror_demon_chamber", "starving_rats_lair"),
    ("starving_rats_lair", "skull_platform_room"),
    ("starving_rats_lair", "hidden_trap_potion"),
    ("skull_platform_room", "two_goblins_crossing"),
    ("two_goblins_crossing", "ruby_orb_pit"),
    ("two_goblins_crossing", "mushroom_cavern"),
    ("ruby_orb_pit", "old_man_horath"),
    ("old_man_horath", "skeleton_warrior_crypt"),
    ("skeleton_warrior_crypt", "mushroom_cavern"),
    ("skeleton_warrior_crypt", "scroll_alcove"),
    ("skeleton_warrior_crypt", "rolling_boulder_corridor"),
    ("mushroom_cavern", "prisoner_cell"),
    ("mushroom_cavern", "sapphire_iron_key_room"),
    ("sapphire_iron_key_room", "dead_orcs_passage"),
    ("dead_orcs_passage", "throm_barbarian_hall"),
    ("throm_barbarian_hall", "hidden_trap_potion"),
    ("throm_barbarian_hall", "stalactites_tunnel"),
    ("hidden_trap_potion", "chamber_of_dead"),
    ("hidden_trap_potion", "two_cave_trolls_cavern"),
    ("stalactites_tunnel", "two_cave_trolls_cavern"),
    ("stalactites_tunnel", "the_message_corridor"),
    ("the_message_corridor", "scorpion_lair"),
    ("scorpion_lair", "dwarf_trialmaster_chamber"),
    ("dwarf_trialmaster_chamber", "minotaur_arena"),
    ("dwarf_trialmaster_chamber", "insects_fake_passage"),
    ("dwarf_trialmaster_chamber", "corrosive_slime_riverbank"),
    ("insects_fake_passage", "servant_passage"),
    ("two_cave_trolls_cavern", "medusa_lair"),
    ("two_cave_trolls_cavern", "dead_elf_cavern"),
    ("medusa_lair", "leprechauns_corridor"),
    ("leprechauns_corridor", "chasm_helmet_ledge"),
    ("servant_passage", "doppelganger_potion_room"),
    ("doppelganger_potion_room", "troglodytes_river"),
    ("dead_elf_cavern", "brass_bell_alcove"),
    ("dead_elf_cavern", "troglodytes_river"),
    ("troglodytes_river", "chasm_helmet_ledge"),
    ("troglodytes_river", "corrosive_slime_riverbank"),
    ("troglodytes_river", "basket_man_crossing"),
    ("chasm_helmet_ledge", "bloodbeast_lair"),
    ("corrosive_slime_riverbank", "sherubs_fountains"),
    ("corrosive_slime_riverbank", "imitator_pearl_chamber"),
    ("imitator_pearl_chamber", "ivy_troll_woman_room"),
    ("basket_man_crossing", "bloodbeast_lair"),
    ("basket_man_crossing", "ivy_troll_woman_room"),
    ("ivy_troll_woman_room", "pit_fiend_armory"),
    ("ivy_troll_woman_room", "ninja_chamber"),
    ("pit_fiend_armory", "ninja_chamber"),
    ("ninja_chamber", "trap_dead_end"),
    ("ninja_chamber", "bloodbeast_lair"),
    ("bloodbeast_lair", "manticore_hall"),
    ("manticore_hall", "gnome_trialmaster_exit"),
]

GRAPH = {point: [] for point in PATHS}
for point_a, point_b in CONNECTIONS:
    GRAPH[point_a].append(point_b)
    GRAPH[point_b].append(point_a)

DIRECTION_NAMES = {
    "north": (0, -1),
    "south": (0, 1),
    "east": (1, 0),
    "west": (-1, 0),
}

current_point = "start"
player_x, player_y = PATHS[current_point]

command = ""
history = [
    "DEATHTRAP DUNGEON TERMINAL",
    "Type 'help' to see available commands.",
    "You are the red dot at the bottom entrance.",
    "Movement is restricted to the dungeon corridors.",
]

clock = pygame.time.Clock()


def add_message(message):
    history.append(message)
    if len(history) > 100:
        history.pop(0)


def available_directions():
    """Return directions that have a connected corridor from this point."""
    options = []
    x, y = PATHS[current_point]

    for neighbour in GRAPH[current_point]:
        nx, ny = PATHS[neighbour]
        dx = nx - x
        dy = ny - y

        if abs(dx) >= abs(dy):
            direction = "east" if dx > 0 else "west"
        else:
            direction = "south" if dy > 0 else "north"

        if direction not in options:
            options.append(direction)

    return options


def move_player(direction):
    """Move to the next connected waypoint in the requested direction."""
    global current_point, player_x, player_y

    x, y = PATHS[current_point]
    candidates = []

    for neighbour in GRAPH[current_point]:
        nx, ny = PATHS[neighbour]
        dx = nx - x
        dy = ny - y

        if direction == "north" and dy < 0 and abs(dy) >= abs(dx):
            candidates.append((abs(dy), neighbour))
        elif direction == "south" and dy > 0 and abs(dy) >= abs(dx):
            candidates.append((abs(dy), neighbour))
        elif direction == "east" and dx > 0 and abs(dx) >= abs(dy):
            candidates.append((abs(dx), neighbour))
        elif direction == "west" and dx < 0 and abs(dx) >= abs(dy):
            candidates.append((abs(dx), neighbour))

    if not candidates:
        add_message("You cannot go " + direction + " from here. The corridor is blocked.")
        add_message("Available directions: " + ", ".join(available_directions()))
        return

    _, next_point = candidates[0]
    current_point = next_point
    player_x, player_y = PATHS[current_point]
    add_message("You move " + direction + ".")
    add_message("Position: " + current_point.replace("_", " ").title() + ".")


def process_command(cmd):
    cmd = cmd.strip().lower()
    if not cmd:
        return

    add_message("> " + cmd)

    if cmd in ("help", "?"):
        add_message("AVAILABLE COMMANDS:")
        add_message("north / south / east / west - Move along a corridor")
        add_message("look - See exits from your current position")
        add_message("map - Display map information")
        add_message("inventory - Check inventory")
        add_message("clear - Clear console")
        add_message("quit - Close the game")
    elif cmd == "look":
        exits = available_directions()
        add_message("You are at: " + current_point.replace("_", " ").title())
        add_message("Open corridors: " + (", ".join(exits) if exits else "none"))
    elif cmd == "map":
        add_message("Deathtrap Dungeon map loaded.")
        add_message("Your red marker can only follow connected corridor links.")
    elif cmd == "inventory":
        add_message("Your inventory is currently empty.")
    elif cmd in DIRECTION_NAMES:
        move_player(cmd)
    elif cmd == "clear":
        history.clear()
    elif cmd in ("quit", "exit"):
        pygame.event.post(pygame.event.Event(pygame.QUIT))
    else:
        add_message("Unknown command. Type 'help'.")


def run():
    screen.fill(BLACK)
    window_width, window_height = screen.get_size()
    console_height = 230
    map_area_height = max(100, window_height - console_height - 60)

    title = title_font.render("DEATHTRAP DUNGEON", True, GREEN)
    screen.blit(title, (20, 10))

    map_rect = pygame.Rect(20, 50, window_width - 40, map_area_height)
    base_ratio = min(
        map_rect.width / dungeon.get_width(),
        map_rect.height / dungeon.get_height()
    )
    map_ratio = base_ratio * 2.4

    map_width = max(1, int(dungeon.get_width() * map_ratio))
    map_height = max(1, int(dungeon.get_height() * map_ratio))
    scaled_map = pygame.transform.smoothscale(dungeon, (map_width, map_height))

    map_x = map_rect.centerx - int(player_x * map_ratio)
    map_y = map_rect.centery - int(player_y * map_ratio)
    map_x = min(map_rect.left, max(map_rect.right - map_width, map_x))
    map_y = min(map_rect.top, max(map_rect.bottom - map_height, map_y))

    screen.set_clip(map_rect)
    screen.blit(scaled_map, (map_x, map_y))

    dot_x = map_x + int(player_x * map_ratio)
    dot_y = map_y + int(player_y * map_ratio)
    pygame.draw.circle(screen, (20, 20, 20), (dot_x, dot_y), 10)
    pygame.draw.circle(screen, RED, (dot_x, dot_y), 7)
    screen.set_clip(None)

    pygame.draw.rect(screen, GREEN, map_rect, 1)
    console_y = window_height - console_height

    pygame.draw.rect(screen, DARK_GREY, (0, console_y, window_width, console_height))
    pygame.draw.line(
        screen, GREEN, (0, console_y), (window_width, console_y), 2
    )

    heading = font.render("COMMAND CONSOLE", True, GREEN)
    screen.blit(heading, (15, console_y + 10))

    visible_lines = 7
    for i, line in enumerate(history[-visible_lines:]):
        rendered_line = font.render(line, True, WHITE)
        screen.blit(rendered_line, (15, console_y + 40 + i * 21))

    input_y = window_height - 38
    pygame.draw.rect(screen, BLACK, (10, input_y - 5, window_width - 20, 30))
    input_text = font.render("> " + command + "_", True, GREEN)
    screen.blit(input_text, (18, input_y))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.VIDEORESIZE:
            screen = pygame.display.set_mode(event.size, pygame.RESIZABLE)

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                process_command(command)
                command = ""

            elif event.key == pygame.K_BACKSPACE:
                command = command[:-1]

            elif event.key == pygame.K_ESCAPE:
                running = False

            else:
                if event.unicode and event.unicode.isprintable():
                    command += event.unicode

    pygame.display.flip()
    clock.tick(60)


run()

pygame.quit()
sys.exit()