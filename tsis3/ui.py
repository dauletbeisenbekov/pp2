import pygame
from persistence import save_settings

WHITE, BLACK, GRAY, LIGHT_GRAY, RED, GREEN, BLUE, YELLOW, ORANGE = (255,255,255), (0,0,0), (100,100,100), (200,200,200), (255,0,0), (0,255,0), (0,0,255), (255,255,0), (255,165,0)
font = None

def txt(surf, text, size, x, y, color=WHITE, center=False):
    f = pygame.font.Font(font, size)
    ts = f.render(text, True, color)
    r = ts.get_rect()
    if center: r.center = (x, y)
    else: r.topleft = (x, y)
    surf.blit(ts, r)

def btn(surf, rect, text, size, color, hover=False):
    c = tuple(min(255, ch+50) for ch in color) if hover else color
    pygame.draw.rect(surf, c, rect, border_radius=5)
    pygame.draw.rect(surf, BLACK, rect, 2, border_radius=5)
    txt(surf, text, size, rect.centerx, rect.centery, BLACK, center=True)

def main_menu(screen, clock, settings, leaderboard):
    btns = [
        ("Play", pygame.Rect(300,200,200,50), GREEN),
        ("Leaderboard", pygame.Rect(300,270,200,50), BLUE),
        ("Settings", pygame.Rect(300,340,200,50), ORANGE),
        ("Quit", pygame.Rect(300,410,200,50), RED)
    ]
    while True:
        screen.fill(BLACK)
        txt(screen, "Racer Extended", 60, 400, 100, WHITE, center=True)
        mp = pygame.mouse.get_pos()
        for t, r, c in btns:
            btn(screen, r, t, 30, c, r.collidepoint(mp))
        for e in pygame.event.get():
            if e.type == pygame.QUIT: return "quit", settings, leaderboard
            if e.type == pygame.MOUSEBUTTONDOWN:
                if btns[0][1].collidepoint(mp): return "get_name", settings, leaderboard
                if btns[1][1].collidepoint(mp): return "leaderboard", settings, leaderboard
                if btns[2][1].collidepoint(mp): return "settings", settings, leaderboard
                if btns[3][1].collidepoint(mp): return "quit", settings, leaderboard
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_p: return "get_name", settings, leaderboard
                if e.key == pygame.K_l: return "leaderboard", settings, leaderboard
                if e.key == pygame.K_s: return "settings", settings, leaderboard
                if e.key == pygame.K_q: return "quit", settings, leaderboard
        pygame.display.flip()
        clock.tick(30)

def get_username_screen(screen, clock, settings):
    name = ""
    while True:
        screen.fill(BLACK)
        txt(screen, "Enter your name:", 40, 400, 200, WHITE, center=True)
        txt(screen, name + ("|" if pygame.time.get_ticks()%1000<500 else ""), 30, 400, 300, WHITE, center=True)
        txt(screen, "Press ENTER to start", 25, 400, 400, GRAY, center=True)
        for e in pygame.event.get():
            if e.type == pygame.QUIT: return "quit", name
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_RETURN:
                    if name.strip()=="": name="Player"
                    return "playing", name
                elif e.key == pygame.K_BACKSPACE: name = name[:-1]
                elif len(name)<15 and e.unicode.isprintable(): name += e.unicode
        pygame.display.flip()
        clock.tick(30)

def settings_screen(screen, clock, settings):
    car_colors = ["red","blue","green","yellow"]
    diffs = ["easy","medium","hard"]
    s = settings.copy()
    while True:
        screen.fill(BLACK)
        txt(screen, "Settings", 50, 400, 50, WHITE, center=True)
        sound_r = pygame.Rect(250,150,300,50)
        car_r = pygame.Rect(250,220,300,50)
        diff_r = pygame.Rect(250,290,300,50)
        back_r = pygame.Rect(300,380,200,50)
        btn(screen, sound_r, f"Sound: {'ON' if s['sound'] else 'OFF'}", 30, GRAY if s["sound"] else RED)
        btn(screen, car_r, f"Car Color: {s['car_color'].capitalize()}", 30, LIGHT_GRAY)
        btn(screen, diff_r, f"Difficulty: {s['difficulty'].capitalize()}", 30, ORANGE)
        btn(screen, back_r, "Back", 30, BLUE)
        mp = pygame.mouse.get_pos()
        for e in pygame.event.get():
            if e.type == pygame.QUIT: return "quit", settings
            if e.type == pygame.MOUSEBUTTONDOWN:
                if sound_r.collidepoint(mp): s["sound"] = not s["sound"]
                elif car_r.collidepoint(mp): s["car_color"] = car_colors[(car_colors.index(s["car_color"])+1)%4]
                elif diff_r.collidepoint(mp): s["difficulty"] = diffs[(diffs.index(s["difficulty"])+1)%3]
                elif back_r.collidepoint(mp): save_settings(s); return "menu", s
            if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE: save_settings(s); return "menu", s
        pygame.display.flip()
        clock.tick(30)

def leaderboard_screen(screen, clock, settings, leaderboard):
    while True:
        screen.fill(BLACK)
        txt(screen, "Top 10 Scores", 45, 400, 50, WHITE, center=True)
        y = 130
        if leaderboard:
            for i, e in enumerate(leaderboard[:10]):
                txt(screen, f"{i+1}. {e['name']}  Score: {e['score']}  Dist: {e['distance']}m", 25, 100, y, WHITE)
                y += 35
        else: txt(screen, "No scores yet!", 30, 400, 250, GRAY, center=True)
        back_r = pygame.Rect(300,500,200,50)
        btn(screen, back_r, "Back", 30, BLUE)
        mp = pygame.mouse.get_pos()
        for e in pygame.event.get():
            if e.type == pygame.QUIT: return "quit", leaderboard
            if e.type == pygame.MOUSEBUTTONDOWN and back_r.collidepoint(mp): return "menu", leaderboard
            if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE: return "menu", leaderboard
        pygame.display.flip()
        clock.tick(30)

def game_over_screen(screen, clock, settings, leaderboard, result, username):
    from persistence import save_leaderboard
    leaderboard.append({"name":username,"score":result["score"],"distance":result["distance"]})
    leaderboard = sorted(leaderboard, key=lambda x: x["score"], reverse=True)[:10]
    save_leaderboard(leaderboard)
    while True:
        screen.fill(BLACK)
        txt(screen, "Game Over", 60, 400, 100, RED, center=True)
        txt(screen, f"Score: {result['score']}   Distance: {result['distance']}m   Coins: {result['coins']}", 30, 400, 200, WHITE, center=True)
        retry_r = pygame.Rect(300,300,200,50)
        menu_r = pygame.Rect(300,380,200,50)
        btn(screen, retry_r, "Retry", 30, GREEN)
        btn(screen, menu_r, "Main Menu", 30, BLUE)
        mp = pygame.mouse.get_pos()
        for e in pygame.event.get():
            if e.type == pygame.QUIT: return "quit", leaderboard
            if e.type == pygame.MOUSEBUTTONDOWN:
                if retry_r.collidepoint(mp): return "playing", leaderboard
                if menu_r.collidepoint(mp): return "menu", leaderboard
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_r: return "playing", leaderboard
                if e.key == pygame.K_ESCAPE: return "menu", leaderboard
        pygame.display.flip()
        clock.tick(30)

def win_screen(screen, clock, settings, leaderboard, result, username):
    from persistence import save_leaderboard
    leaderboard.append({"name":username,"score":result["score"],"distance":result["distance"]})
    leaderboard = sorted(leaderboard, key=lambda x: x["score"], reverse=True)[:10]
    save_leaderboard(leaderboard)
    while True:
        screen.fill(BLACK)
        txt(screen, "You Win!", 60, 400, 100, GREEN, center=True)
        txt(screen, f"Score: {result['score']}   Distance: {result['distance']}m   Coins: {result['coins']}", 30, 400, 200, WHITE, center=True)
        retry_r = pygame.Rect(300,300,200,50)
        menu_r = pygame.Rect(300,380,200,50)
        btn(screen, retry_r, "Retry", 30, GREEN)
        btn(screen, menu_r, "Main Menu", 30, BLUE)
        mp = pygame.mouse.get_pos()
        for e in pygame.event.get():
            if e.type == pygame.QUIT: return "quit", leaderboard
            if e.type == pygame.MOUSEBUTTONDOWN:
                if retry_r.collidepoint(mp): return "playing", leaderboard
                if menu_r.collidepoint(mp): return "menu", leaderboard
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_r: return "playing", leaderboard
                if e.key == pygame.K_ESCAPE: return "menu", leaderboard
        pygame.display.flip()
        clock.tick(30)