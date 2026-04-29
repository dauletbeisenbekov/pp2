import sys
from pathlib import Path

import pygame

from racer import run_game
from ui import (
    main_menu,
    settings_screen,
    leaderboard_screen,
    game_over_screen,
    get_username_screen,
    win_screen,
)
from persistence import load_settings, save_settings, load_leaderboard, save_leaderboard
from assets_loader import load_assets

W, H = 800, 600
FPS = 60

STATES = {
    "menu": "menu",
    "get_name": "get_name",
    "playing": "playing",
    "game_over": "game_over",
    "leaderboard": "leaderboard",
    "settings": "settings",
    "win": "win",
    "quit": "quit",
}


def main():
    pygame.init()
    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Racer Extended")
    clock = pygame.time.Clock()

    assets_dir = Path(__file__).parent / "assets"
    assets = load_assets(assets_dir)

    settings = load_settings()
    leaderboard = load_leaderboard()

    state = STATES["menu"]
    username = "Player"
    result = {}

    while True:
        if state == "menu":
            state, settings, leaderboard = main_menu(screen, clock, settings, leaderboard)

        elif state == "get_name":
            state, username = get_username_screen(screen, clock, settings)

        elif state == "playing":
            state, result = run_game(screen, clock, settings, username, assets)

        elif state == "game_over":
            state, leaderboard = game_over_screen(screen, clock, settings, leaderboard, result, username)

        elif state == "win":
            state, leaderboard = win_screen(screen, clock, settings, leaderboard, result, username)

        elif state == "leaderboard":
            state, leaderboard = leaderboard_screen(screen, clock, settings, leaderboard)

        elif state == "settings":
            state, settings = settings_screen(screen, clock, settings)

        elif state == "quit":
            save_settings(settings)
            save_leaderboard(leaderboard)
            pygame.quit()
            sys.exit()

        clock.tick(FPS)


if __name__ == "__main__":
    main()