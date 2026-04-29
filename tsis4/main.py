import pygame
import sys
import random
import struct
import math
from game import Game
from db import init_db, get_or_create_player, save_game_session, get_leaderboard, get_personal_best
from config import load_settings, save_settings

pygame.init()
pygame.mixer.init()
WIDTH, HEIGHT = 600, 600
BLOCK_SIZE = 20
FPS = 10
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake Game")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 24)
small_font = pygame.font.SysFont("Arial", 18)

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (100, 100, 100)
LIGHT_GRAY = (150, 150, 150)

MENU = 0
PLAYING = 1
GAMEOVER = 2
LEADERBOARD = 3
SETTINGS = 4

def generate_beep_sound(frequency=440, duration=0.1, volume=0.5, sample_rate=22050):
    num_samples = int(sample_rate * duration)
    samples = []
    for i in range(num_samples):
        t = float(i) / sample_rate
        sample = int(volume * 32767 * math.sin(2 * math.pi * frequency * t))
        samples.append(sample)
    raw_data = struct.pack('<' + 'h' * len(samples), *samples)
    return pygame.mixer.Sound(buffer=raw_data)

def generate_gameover_sound():
    sample_rate = 22050
    duration = 0.3
    num_samples = int(sample_rate * duration)
    samples = []
    for i in range(num_samples):
        t = float(i) / sample_rate
        freq = 440 * (1 - t / duration) + 220
        sample = int(0.5 * 32767 * math.sin(2 * math.pi * freq * t))
        samples.append(sample)
    raw_data = struct.pack('<' + 'h' * len(samples), *samples)
    return pygame.mixer.Sound(buffer=raw_data)

def draw_text(text, font, color, surface, x, y, center=True):
    obj = font.render(text, True, color)
    rect = obj.get_rect()
    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    surface.blit(obj, rect)

def username_entry(screen):
    input_box = pygame.Rect(200, 250, 200, 40)
    color_inactive = GRAY
    color_active = WHITE
    color = color_inactive
    active = False
    text = ''
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if input_box.collidepoint(event.pos):
                    active = not active
                else:
                    active = False
                color = color_active if active else color_inactive
            if event.type == pygame.KEYDOWN:
                if active:
                    if event.key == pygame.K_RETURN:
                        if text.strip():
                            return text.strip()
                    elif event.key == pygame.K_BACKSPACE:
                        text = text[:-1]
                    else:
                        text += event.unicode
        screen.fill(BLACK)
        draw_text("Enter your username:", font, WHITE, screen, WIDTH // 2, 200)
        txt_surface = font.render(text, True, color)
        width = max(200, txt_surface.get_width() + 10)
        input_box.w = width
        screen.blit(txt_surface, (input_box.x + 5, input_box.y + 5))
        pygame.draw.rect(screen, color, input_box, 2)
        pygame.display.flip()
        clock.tick(30)

def main_menu(screen, settings):
    username = username_entry(screen)
    player_id = get_or_create_player(username)
    personal_best = get_personal_best(player_id)

    while True:
        screen.fill(BLACK)
        draw_text("SNAKE GAME", pygame.font.SysFont("Arial", 48), WHITE, screen, WIDTH // 2, 80)
        draw_text(f"Player: {username}  |  Best: {personal_best}", font, WHITE, screen, WIDTH // 2, 140)

        play_rect = pygame.Rect(WIDTH // 2 - 100, 220, 200, 50)
        leaderboard_rect = pygame.Rect(WIDTH // 2 - 100, 290, 200, 50)
        settings_rect = pygame.Rect(WIDTH // 2 - 100, 360, 200, 50)
        quit_rect = pygame.Rect(WIDTH // 2 - 100, 430, 200, 50)

        pygame.draw.rect(screen, GRAY, play_rect)
        pygame.draw.rect(screen, GRAY, leaderboard_rect)
        pygame.draw.rect(screen, GRAY, settings_rect)
        pygame.draw.rect(screen, GRAY, quit_rect)
        draw_text("Play", font, WHITE, screen, play_rect.centerx, play_rect.centery)
        draw_text("Leaderboard", font, WHITE, screen, leaderboard_rect.centerx, leaderboard_rect.centery)
        draw_text("Settings", font, WHITE, screen, settings_rect.centerx, settings_rect.centery)
        draw_text("Quit", font, WHITE, screen, quit_rect.centerx, quit_rect.centery)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if play_rect.collidepoint(event.pos):
                    return PLAYING, player_id, username
                if leaderboard_rect.collidepoint(event.pos):
                    return LEADERBOARD, player_id, username
                if settings_rect.collidepoint(event.pos):
                    return SETTINGS, player_id, username
                if quit_rect.collidepoint(event.pos):
                    pygame.quit()
                    sys.exit()
        pygame.display.flip()
        clock.tick(30)

def game_over_screen(screen, score, level, personal_best, player_id, username, settings, gameover_sound):
    save_game_session(player_id, score, level)
    new_best = max(personal_best, score)
    if gameover_sound and settings['sound']:
        gameover_sound.play()
    while True:
        screen.fill(BLACK)
        draw_text("GAME OVER", pygame.font.SysFont("Arial", 48), WHITE, screen, WIDTH // 2, 80)
        draw_text(f"Score: {score}  Level: {level}", font, WHITE, screen, WIDTH // 2, 160)
        draw_text(f"Personal Best: {new_best}", font, WHITE, screen, WIDTH // 2, 200)

        retry_rect = pygame.Rect(WIDTH // 2 - 100, 280, 200, 50)
        menu_rect = pygame.Rect(WIDTH // 2 - 100, 350, 200, 50)
        pygame.draw.rect(screen, GRAY, retry_rect)
        pygame.draw.rect(screen, GRAY, menu_rect)
        draw_text("Retry", font, WHITE, screen, retry_rect.centerx, retry_rect.centery)
        draw_text("Main Menu", font, WHITE, screen, menu_rect.centerx, menu_rect.centery)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if retry_rect.collidepoint(event.pos):
                    return PLAYING
                if menu_rect.collidepoint(event.pos):
                    return MENU
        pygame.display.flip()
        clock.tick(30)

def leaderboard_screen(screen, settings):
    data = get_leaderboard(10)
    while True:
        screen.fill(BLACK)
        draw_text("LEADERBOARD", pygame.font.SysFont("Arial", 40), WHITE, screen, WIDTH // 2, 40)
        y = 100
        draw_text("Rank  Username           Score  Level  Date", font, WHITE, screen, WIDTH // 2, y, center=False)
        y += 30
        for i, row in enumerate(data):
            username, score, level, date = row
            date_str = date.strftime("%Y-%m-%d") if date else ""
            text = f"{i+1:4d}  {username[:15]:15s}  {score:5d}  {level:3d}  {date_str}"
            draw_text(text, font, WHITE, screen, 20, y, center=False)
            y += 25
            if i >= 9:
                break
        back_rect = pygame.Rect(WIDTH // 2 - 50, HEIGHT - 80, 100, 50)
        pygame.draw.rect(screen, GRAY, back_rect)
        draw_text("Back", font, WHITE, screen, back_rect.centerx, back_rect.centery)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if back_rect.collidepoint(event.pos):
                    return
        pygame.display.flip()
        clock.tick(30)

def settings_screen(screen, settings):
    color_preview_rect = pygame.Rect(WIDTH // 2 - 40, 310, 80, 40)
    r_plus_rect = pygame.Rect(WIDTH // 2 - 160, 370, 100, 30)
    g_plus_rect = pygame.Rect(WIDTH // 2 - 50, 370, 100, 30)
    b_plus_rect = pygame.Rect(WIDTH // 2 + 60, 370, 100, 30)

    while True:
        screen.fill(BLACK)
        draw_text("SETTINGS", pygame.font.SysFont("Arial", 40), WHITE, screen, WIDTH // 2, 60)

        grid_text = f"Grid Overlay: {'ON' if settings['grid_overlay'] else 'OFF'}"
        draw_text(grid_text, font, WHITE, screen, WIDTH // 2, 150)
        toggle_grid_rect = pygame.Rect(WIDTH // 2 - 50, 180, 100, 40)
        pygame.draw.rect(screen, GRAY, toggle_grid_rect)
        draw_text("Toggle", font, WHITE, screen, toggle_grid_rect.centerx, toggle_grid_rect.centery)

        sound_text = f"Sound: {'ON' if settings['sound'] else 'OFF'}"
        draw_text(sound_text, font, WHITE, screen, WIDTH // 2, 230)
        toggle_sound_rect = pygame.Rect(WIDTH // 2 - 50, 260, 100, 40)
        pygame.draw.rect(screen, GRAY, toggle_sound_rect)
        draw_text("Toggle", font, WHITE, screen, toggle_sound_rect.centerx, toggle_sound_rect.centery)

        draw_text("Snake Color:", font, WHITE, screen, WIDTH // 2 - 100, 330, center=False)
        pygame.draw.rect(screen, settings['snake_color'], color_preview_rect)
        pygame.draw.rect(screen, WHITE, color_preview_rect, 2)

        r_color = (200, 50, 50)
        g_color = (50, 200, 50)
        b_color = (50, 50, 200)

        pygame.draw.rect(screen, r_color, r_plus_rect)
        draw_text(f"R:{settings['snake_color'][0]}", small_font, WHITE, screen, r_plus_rect.centerx, r_plus_rect.centery)

        pygame.draw.rect(screen, g_color, g_plus_rect)
        draw_text(f"G:{settings['snake_color'][1]}", small_font, WHITE, screen, g_plus_rect.centerx, g_plus_rect.centery)

        pygame.draw.rect(screen, b_color, b_plus_rect)
        draw_text(f"B:{settings['snake_color'][2]}", small_font, WHITE, screen, b_plus_rect.centerx, b_plus_rect.centery)

        save_rect = pygame.Rect(WIDTH // 2 - 100, 440, 200, 50)
        pygame.draw.rect(screen, GRAY, save_rect)
        draw_text("Save & Back", font, WHITE, screen, save_rect.centerx, save_rect.centery)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                pos = event.pos
                if toggle_grid_rect.collidepoint(pos):
                    settings['grid_overlay'] = not settings['grid_overlay']
                elif toggle_sound_rect.collidepoint(pos):
                    settings['sound'] = not settings['sound']
                elif r_plus_rect.collidepoint(pos):
                    settings['snake_color'][0] = (settings['snake_color'][0] + 30) % 256
                elif g_plus_rect.collidepoint(pos):
                    settings['snake_color'][1] = (settings['snake_color'][1] + 30) % 256
                elif b_plus_rect.collidepoint(pos):
                    settings['snake_color'][2] = (settings['snake_color'][2] + 30) % 256
                elif save_rect.collidepoint(pos):
                    save_settings(settings)
                    return
        pygame.display.flip()
        clock.tick(30)

def game_loop(screen, player_id, username, settings):
    eat_sound = None
    gameover_sound = None
    if settings['sound']:
        try:
            eat_sound = pygame.mixer.Sound("assets/eat.wav")
        except:
            eat_sound = generate_beep_sound(600, 0.08)
        try:
            gameover_sound = pygame.mixer.Sound("assets/gameover.wav")
        except:
            gameover_sound = generate_gameover_sound()

    game = Game(WIDTH, HEIGHT, BLOCK_SIZE, settings, eat_sound)
    game.spawn_food()
    personal_best = get_personal_best(player_id)
    move_timer = 0
    running = True

    while running:
        dt = clock.tick(FPS)
        current_ticks = pygame.time.get_ticks()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP and game.snake.direction != (0, 1):
                    game.snake.direction = (0, -1)
                elif event.key == pygame.K_DOWN and game.snake.direction != (0, -1):
                    game.snake.direction = (0, 1)
                elif event.key == pygame.K_LEFT and game.snake.direction != (1, 0):
                    game.snake.direction = (-1, 0)
                elif event.key == pygame.K_RIGHT and game.snake.direction != (-1, 0):
                    game.snake.direction = (1, 0)

        base_delay = max(50, 150 - (game.level - 1) * 10)
        move_delay = base_delay / game.speed_modifier
        move_timer += clock.get_time()
        if move_timer >= move_delay:
            game_over = game.update()
            move_timer = 0
            if game_over:
                return GAMEOVER, game.score, game.level, gameover_sound
            if game.food is None:
                game.spawn_food()
            if game.power_up is None and random.random() < 0.005:
                game.spawn_power_up()

        game.draw(screen)
        draw_text(f"Score: {game.score}  Level: {game.level}  Best: {personal_best}", font, WHITE, screen, WIDTH // 2, 10)
        pygame.display.flip()

def main():
    settings = load_settings()
    init_db()
    state = MENU
    player_id = None
    username = ""
    running = True

    while running:
        if state == MENU:
            state, player_id, username = main_menu(SCREEN, settings)
        elif state == PLAYING:
            state, score, level, gameover_sound = game_loop(SCREEN, player_id, username, settings)
            if state == GAMEOVER:
                state = game_over_screen(SCREEN, score, level, get_personal_best(player_id), player_id, username, settings, gameover_sound)
        elif state == LEADERBOARD:
            leaderboard_screen(SCREEN, settings)
            state = MENU
        elif state == SETTINGS:
            settings_screen(SCREEN, settings)
            state = MENU
        elif state == GAMEOVER:
            pass
    pygame.quit()

if __name__ == "__main__":
    main()