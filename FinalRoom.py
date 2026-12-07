# Keep track of gems already placed into the door
inserted_gems = set()

def gem_key(current_room, inventory):
    door_room = "Gnome Trialmaster's Exit"
    required_gems = {"ruby", "sapphire", "emerald"}

    # Stop if the player isn't in the room with the door
    if current_room != door_room:
        return False

    # Check if the player has any of the needed gems in their inventory
    gems_to_insert = required_gems.intersection(inventory)

    # Move those gems from the player's inventory into the door
    for gem in gems_to_insert:
        inventory.remove(gem)
        inserted_gems.add(gem)
        print(f"You place the {gem} into the door slot.")

    # Check if all 3 gems are now in the door
    if inserted_gems == required_gems:
        print("All three gems glow in unison! The grand door unlocks.")
        return True
    else:
        missing_gems = required_gems - inserted_gems
        print(f"The door remains locked. You still need: {', '.join(missing_gems)}.")
        return False[]