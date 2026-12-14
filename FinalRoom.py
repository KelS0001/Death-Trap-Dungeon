"""Final Trialmaster gate. The authored final-room description specifies these gems."""
REQUIRED_GEMS = {"sapphire", "emerald", "diamond"}

def gem_key(current_room, inventory):
    if current_room not in ("Gnome Trialmaster's Exit", "gnome_trialmaster_exit"):
        return False
    carried = {item.lower(): item for item in inventory}
    missing = REQUIRED_GEMS - set(carried)
    if missing:
        print("The door remains locked. You still need: " + ", ".join(sorted(missing)) + ".")
        return False
    for gem in REQUIRED_GEMS:
        original = carried[gem]
        inventory.remove(original)
        print(f"You place the {gem} into the door slot.")
    print("All three gems glow in unison! The grand door unlocks.")
    return True
