# Deathtrap Dungeon — Map & Adventure Terminal

This build combines the illustrated dungeon map with a command-driven adventure terminal.

## Run

1. Install Python 3.10 or newer.
2. Open a terminal in this folder.
3. Install the only runtime dependency:

   ```powershell
   python -m pip install -r requirements.txt
   ```

4. Launch:

   ```powershell
   python main.py
   ```

## Interface

- The upper panel displays the supplied illustrated map and follows your current position.
- The lower panel is the adventure terminal.
- Type commands and press Enter.
- Use the mouse wheel to scroll terminal history.
- Press Escape to close; progress is saved automatically.

## Commands

- `HELP` — list commands
- `NORTH`, `SOUTH`, `EAST`, `WEST` (or `N`, `S`, `E`, `W`) — move along a connected corridor
- `GO <place>` — choose a named connected destination
- `LOOK` — inspect the room, exits and visible items
- `TAKE <item>` — collect an item
- `INVENTORY` / `STATS` — inspect your character
- `ATTACK` — resolve one 2d6 combat round
- `LUCK` — resolve a combat round and use Luck to adjust damage
- `FLEE` — retreat from an encounter
- `USE <item>`, `EAT`, `READ`, `UNLOCK`
- `SAVE`, `RESTART`, `CLEAR`, `QUIT`

## Project notes

- `map_data.json` contains the 62 map positions and 76 corridor links taken from the supplied `Deathtrap_map.py`.
- `world_data.json` contains the room titles, descriptions, exits and room items from `all rooms.txt`.
- `dungeon_map.webp` is the supplied illustrated map.
- `saves/saveSlot1.json` stores player progress.
- The encounter catalogue uses the project's `data/monsters.csv`.

This is a playable adaptation of the repository's own room/map data and Fighting Fantasy-style mechanics. It is not a complete, section-by-section transcription of the published book. Room-specific book choices, puzzles and some special item interactions still need to be filled in from the user's own copy.
