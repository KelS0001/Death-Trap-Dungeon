import monsters
import Deathtrap_map
from data_handler import saveSlot1, save_game
import audio_handler


def setup_player() -> None:
    """Prompts the player to enter a name (or keep their saved name) and saves it."""
    saved_name = saveSlot1.get("player_name", "Challenger")

    # If a custom name already exists in saveSlot1.json, offer to continue or start fresh
    if saved_name != "Challenger":
        choice = input(f"Welcome back, {saved_name}! Continue as {saved_name}? (y/n): ").strip().lower()
        if choice == "y":
            return

    while True:
        name = input("Enter your challenger's name: ").strip()
        if name:
            saveSlot1["player_name"] = name
            save_game()
            print(f"Good luck in Baron Sukumvit's dungeon, {name}!\n")
            break
        print("Name cannot be empty. Please try again.")


def main() -> None:
    # Start the dungeon theme in the background (won't block input() calls)
    audio_handler.play_loop("OST/mainTheme.mp3", volume=0.4)

    try:
        setup_player()
        # Your main dungeon exploration / combat loop goes here
        # e.g., Deathtrap_map.start_adventure()
    finally:
        # Ensures the music cleanly stops even if the player exits with Ctrl+C
        audio_handler.stop(fade_ms=500)


if __name__ == "__main__":
    main()
