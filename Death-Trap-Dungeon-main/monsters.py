import random
from dataclasses import dataclass
from typing import List, Optional, Union

from data_handler import monstersData, saveSlot1, save_game


@dataclass
class ActiveMonster:
    """Represents a live monster instance during combat."""
    monster_id: int
    name: str
    skill: int
    stamina: int
    max_stamina: int
    group_size: int
    is_boss: bool
    special_rules: Optional[str]
    notes: Optional[str]

    @property
    def is_alive(self) -> bool:
        return self.stamina > 0


def get_monster(monster_id: int) -> Optional[ActiveMonster]:
    """Fetches a single monster by ID from monstersData and returns an ActiveMonster."""
    row = monstersData.loc[monstersData["monster_id"] == monster_id]
    if row.empty:
        return None

    data = row.iloc[0]
    special = None if str(data["special_rules"]) in ("None", "nan") else str(data["special_rules"])
    notes = None if str(data["notes"]) in ("None", "nan") else str(data["notes"])

    return ActiveMonster(
        monster_id=int(data["monster_id"]),
        name=str(data["name"]),
        skill=int(data["skill"]),
        stamina=int(data["stamina"]),
        max_stamina=int(data["stamina"]),
        group_size=int(data["group_size"]),
        is_boss=bool(data["is_boss"]),
        special_rules=special,
        notes=notes,
    )


def get_monsters_by_name(name_query: str) -> List[ActiveMonster]:
    """Case-insensitive search for monsters matching a partial name (e.g., 'Orc')."""
    matches = monstersData[
        monstersData["name"].str.contains(name_query, case=False, na=False)
    ]
    return [m for mid in matches["monster_id"] if (m := get_monster(int(mid))) is not None]


def spawn_monsters(
    target: Optional[Union[int, str, List[int]]] = None,
    count: int = 1,
    include_bosses: bool = False,
) -> List[ActiveMonster]:
    """
    Universal monster spawner for main.py.

    Args:
        target:
            - int: Spawns a specific monster by monster_id (e.g., 42 for Bloodbeast)
            - list[int]: Spawns a group by IDs (e.g., [1, 2] for First & Second Orc)
            - str: Spawns matching monsters by name (e.g., "Guard Dog")
            - None: Spawns random monster(s) from monsters.csv
        count: Number of monsters to spawn when target is None or a single int.
        include_bosses: Whether random spawns can pick boss monsters.

    Returns:
        A list of ActiveMonster objects ready for combat.
    """
    if isinstance(target, list):
        return [m for mid in target if (m := get_monster(mid)) is not None]

    if isinstance(target, int):
        return [m for _ in range(count) if (m := get_monster(target)) is not None]

    if isinstance(target, str):
        return get_monsters_by_name(target)

    pool = monstersData if include_bosses else monstersData[~monstersData["is_boss"]]
    if pool.empty:
        return []

    sampled_ids = pool.sample(n=min(count, len(pool)))["monster_id"].tolist()
    return [m for mid in sampled_ids if (m := get_monster(int(mid))) is not None]


def roll_2d6() -> int:
    """Rolls two six-sided dice."""
    return random.randint(1, 6) + random.randint(1, 6)


def test_luck() -> bool:
    """Performs a Fighting Fantasy Luck test and decrements player luck in saveSlot1."""
    current_luck = saveSlot1.get("luck", 0)
    if current_luck <= 0:
        return False

    roll = roll_2d6()
    is_lucky = roll <= current_luck
    saveSlot1["luck"] = current_luck - 1
    save_game()
    return is_lucky


def resolve_attack_round(
    monster: ActiveMonster,
    use_luck: bool = False,
    bloodbeast_clue_read: bool = False,
    bloodbeast_wounds_taken: int = 0,
) -> dict:
    """
    Resolves one Fighting Fantasy Attack Round between saveSlot1 player and a monster.
    Returns a dictionary detailing rolls, damage dealt, and updated states.
    """
    player_skill = saveSlot1.get("skill", 7)
    player_roll = roll_2d6()
    monster_roll = roll_2d6()

    player_attack = player_roll + player_skill
    monster_attack = monster_roll + monster.skill

    result = {
        "monster_name": monster.name,
        "player_attack": player_attack,
        "monster_attack": monster_attack,
        "outcome": "tie",
        "damage_to_monster": 0,
        "damage_to_player": 0,
        "luck_used": use_luck,
        "luck_success": None,
        "special_triggered": None,
    }

    if player_attack > monster_attack:
        damage = 2
        if use_luck:
            lucky = test_luck()
            result["luck_success"] = lucky
            damage = 4 if lucky else 1

        monster.stamina = max(0, monster.stamina - damage)
        result["outcome"] = "player_hit"
        result["damage_to_monster"] = damage

        if monster.monster_id == 42 and bloodbeast_clue_read:
            if (bloodbeast_wounds_taken + 1) >= 2:
                monster.stamina = 0
                result["special_triggered"] = "Bloodbeast struck in its true eye and flees!"

    elif monster_attack > player_attack:
        damage = 2
        if use_luck:
            lucky = test_luck()
            result["luck_success"] = lucky
            damage = 1 if lucky else 3

        saveSlot1["stamina"] = max(0, saveSlot1.get("stamina", 12) - damage)
        save_game()
        result["outcome"] = "monster_hit"
        result["damage_to_player"] = damage

    return result
