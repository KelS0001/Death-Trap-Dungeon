import pygame

# Track whether the mixer has been initialized
_initialized = False

def _ensure_init():
    global _initialized
    if not _initialized:
        pygame.mixer.init()
        _initialized = True

def play_loop(file_path, volume=0.5, fade_ms=1000):
    """Starts looping a soundtrack in the background without blocking."""
    _ensure_init()
    pygame.mixer.music.load(file_path)
    pygame.mixer.music.set_volume(volume)
    pygame.mixer.music.play(loops=-1, fade_ms=fade_ms)

def stop(fade_ms=1000):
    """Fades out and stops the currently playing soundtrack."""
    if _initialized:
        pygame.mixer.music.fadeout(fade_ms)

def pause():
    if _initialized:
        pygame.mixer.music.pause()

def resume():
    if _initialized:
        pygame.mixer.music.unpause()

def set_volume(volume):
    """Sets volume between 0.0 and 1.0."""
    if _initialized:
        pygame.mixer.music.set_volume(volume)
