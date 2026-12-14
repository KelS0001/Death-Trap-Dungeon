# Deathtrap Dungeon — playable project build

## Run
1. Install Python 3.10 or newer.
2. Open a terminal in this folder.
3. Run `python main.py` (on some Windows installations, use `py main.py`).

This build uses only the Python standard library. The old pygame map viewer and audio
modules are retained in the project, but the playable game currently runs in the
terminal and does not require pygame or pandas.

## Implemented
- Loads the 62-room connected dungeon defined in `all rooms.txt`.
- Directional exploration with blocked-exit checks and room descriptions.
- Room item collection and persistent item state.
- Player Skill, Stamina, Luck, provisions, potions and inventory.
- 2d6 combat against the project's monster catalogue, including selected group fights.
- Selected room hazards, retreat attempts and the final gem gate.
- Save/resume through `saves/saveSlot1.json`.

## Commands
`north`, `south`, `east`, `west`, `up`, `down`, `look`, `take <item>`,
`inventory`, `use <item>`, `read red clue book`, `stats`, `luck`, `save`,
`help`, `quit`.

## Notes
This is a playable adaptation built from the repository's own room descriptions,
map data and monster catalogue. It is not a complete transcription or a verified
section-by-section recreation of the published book. Some rooms in the source map
do not yet have bespoke events or encounters, and the combat special rules are
only partially implemented. The final-room requirement follows the room description
in `all rooms.txt`: sapphire, emerald and diamond.
