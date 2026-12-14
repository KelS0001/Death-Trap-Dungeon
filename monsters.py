"""Fighting Fantasy-style dice and combat helpers."""
import random
from dataclasses import dataclass
from typing import List, Optional, Union
from data_handler import monstersData, saveSlot1, save_game

def _as_bool(value):
    return str(value).strip().lower() in ("true", "1", "yes")

@dataclass
class ActiveMonster:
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
    def is_alive(self):
        return self.stamina > 0

def get_monster(monster_id: int) -> Optional[ActiveMonster]:
    row = next((r for r in monstersData if int(r["monster_id"]) == int(monster_id)), None)
    if row is None:
        return None
    special = row.get("special_rules", "")
    notes = row.get("notes", "")
    return ActiveMonster(
        monster_id=int(row["monster_id"]), name=row["name"],
        skill=int(row["skill"]), stamina=int(row["stamina"]),
        max_stamina=int(row["stamina"]), group_size=int(row.get("group_size", 1)),
        is_boss=_as_bool(row.get("is_boss", "false")),
        special_rules=special if special and special.lower() != "none" else None,
        notes=notes if notes and notes.lower() != "none" else None,
    )

def get_monsters_by_name(name_query: str) -> List[ActiveMonster]:
    return [m for row in monstersData if name_query.lower() in row["name"].lower()
            if (m := get_monster(int(row["monster_id"]))) is not None]

def spawn_monsters(target: Optional[Union[int, str, List[int]]] = None,
                   count: int = 1, include_bosses: bool = False) -> List[ActiveMonster]:
    if isinstance(target, list):
        return [m for mid in target if (m := get_monster(mid)) is not None]
    if isinstance(target, int):
        return [m for _ in range(count) if (m := get_monster(target)) is not None]
    if isinstance(target, str):
        return get_monsters_by_name(target)
    pool = [r for r in monstersData if include_bosses or not _as_bool(r.get("is_boss", "false"))]
    chosen = random.sample(pool, min(count, len(pool))) if pool else []
    return [m for row in chosen if (m := get_monster(int(row["monster_id"]))) is not None]

def roll_2d6():
    return random.randint(1, 6) + random.randint(1, 6)

def test_luck():
    current_luck = saveSlot1.get("luck", 0)
    if current_luck <= 0:
        return False
    lucky = roll_2d6() <= current_luck
    saveSlot1["luck"] = current_luck - 1
    save_game()
    return lucky

def resolve_attack_round(monster: ActiveMonster, use_luck=False,
                         bloodbeast_clue_read=False, bloodbeast_wounds_taken=0):
    player_attack = roll_2d6() + saveSlot1.get("skill", 7)
    monster_attack = roll_2d6() + monster.skill
    result = {"monster_name": monster.name, "player_attack": player_attack,
              "monster_attack": monster_attack, "outcome": "tie",
              "damage_to_monster": 0, "damage_to_player": 0,
              "luck_used": use_luck, "luck_success": None, "special_triggered": None}
    if player_attack > monster_attack:
        damage = 2
        if use_luck:
            lucky = test_luck()
            result["luck_success"] = lucky
            damage = 4 if lucky else 1
        monster.stamina = max(0, monster.stamina - damage)
        result["outcome"], result["damage_to_monster"] = "player_hit", damage
        if monster.monster_id == 42 and bloodbeast_clue_read and bloodbeast_wounds_taken + 1 >= 2:
            monster.stamina = 0
            result["special_triggered"] = "The clue reveals the Bloodbeast's weakness; it retreats."
    elif monster_attack > player_attack:
        damage = 2
        if use_luck:
            lucky = test_luck()
            result["luck_success"] = lucky
            damage = 1 if lucky else 3
        saveSlot1["stamina"] = max(0, saveSlot1.get("stamina", 12) - damage)
        result["outcome"], result["damage_to_player"] = "monster_hit", damage
        save_game()
    return result
