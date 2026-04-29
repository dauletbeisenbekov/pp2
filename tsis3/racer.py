import pygame, random
from ui import txt, WHITE, BLACK, RED, GREEN, BLUE, YELLOW, ORANGE

W, H = 800, 600
LANE_W = 133
ROAD_L = (W - 400)//2
ROAD_R = ROAD_L + 400
LANES = [ROAD_L + LANE_W//2, ROAD_L + LANE_W + LANE_W//2, ROAD_L + 2*LANE_W + LANE_W//2]
FPS = 60
PLAYER_Y = 500
CAR_COLORS = {"red":(255,0,0),"blue":(0,0,255),"green":(0,255,0),"yellow":(255,255,0)}
DIFF = {
    "easy": {"traffic_rate":0.008,"obstacle_rate":0.003,"hazard_rate":0.002,"powerup_rate":0.001,"event_rate":0.0005,"base_speed":3,"max_mul":1.5},
    "medium":{"traffic_rate":0.012,"obstacle_rate":0.006,"hazard_rate":0.004,"powerup_rate":0.0015,"event_rate":0.0008,"base_speed":4,"max_mul":2.0},
    "hard":  {"traffic_rate":0.018,"obstacle_rate":0.01,"hazard_rate":0.007,"powerup_rate":0.002,"event_rate":0.001,"base_speed":5,"max_mul":2.5}
}
TOTAL_DIST = 500


def _blit_center(dst: pygame.Surface, img: pygame.Surface, center: tuple[int, int]) -> None:
    dst.blit(img, img.get_rect(center=center))


class Player:
    def __init__(self, color, sprite_key: str | None = None):
        self.lane = 1
        self.x = LANES[self.lane]
        self.y = PLAYER_Y
        self.w, self.h = 40, 70
        self.rect = pygame.Rect(0,0,self.w,self.h)
        self.rect.center = (self.x, self.y)
        self.base_color = color
        self.color = color
        self.sprite_key = sprite_key
        self.speed = 5
        self.nitro = False
        self.nitro_t = 0
        self.shield = False
        self.hp = 3
        self.coins = 0
        self.score = 0
        self.dist = 0
        self.nitro_dur = 3*FPS

    def move_left(self):
        if self.lane>0: self.lane-=1; self.rect.centerx = LANES[self.lane]
    def move_right(self):
        if self.lane<2: self.lane+=1; self.rect.centerx = LANES[self.lane]

    def update(self):
        if self.nitro:
            self.nitro_t -= 1
            if self.nitro_t <= 0:
                self.nitro = False
                self.speed -= 3
        self.rect.centerx = LANES[self.lane]

    def activate_nitro(self):
        if self.shield: self.shield=False
        if not self.nitro: self.speed += 3
        self.nitro = True
        self.nitro_t = self.nitro_dur

    def activate_shield(self):
        if self.nitro:
            self.nitro=False
            self.speed -= 3
        self.shield = True

    def repair(self): self.hp = min(3, self.hp+1)

    def take_damage(self):
        if self.shield:
            self.shield = False
            return True
        self.hp -= 1
        return self.hp > 0

    def power_text(self):
        if self.nitro: return f"Nitro: {max(1, self.nitro_t//FPS)}s"
        if self.shield: return "Shield ON"
        return ""

    def draw(self, surf, assets=None):
        assets = assets or {}
        img = assets.get(self.sprite_key) if self.sprite_key else None
        if img:
            _blit_center(surf, img, self.rect.center)
        else:
            pygame.draw.rect(surf, self.color, self.rect)
            for cx,cy in [(self.rect.left+5,self.rect.top+10),(self.rect.right-5,self.rect.top+10),
                          (self.rect.left+5,self.rect.bottom-10),(self.rect.right-5,self.rect.bottom-10)]:
                pygame.draw.circle(surf, BLACK, (cx,cy), 4)
        if self.shield:
            pygame.draw.circle(surf, (0,200,255), self.rect.center, self.rect.width//2+4, 2)

class TrafficCar:
    def __init__(self, lane, speed):
        self.lane = lane
        self.x = LANES[lane]
        self.y = -70
        self.speed = speed
        self.rect = pygame.Rect(0,0,40,70)
        self.rect.center = (self.x, self.y)
        self.color = (random.randint(50,200),random.randint(50,200),random.randint(50,200))
    def update(self):
        self.y += self.speed; self.rect.centery = self.y
    def off_screen(self): return self.y > H+70
    def draw(self, surf, assets=None):
        assets = assets or {}
        img = assets.get("traffic_car")
        if img:
            _blit_center(surf, img, self.rect.center)
        else:
            pygame.draw.rect(surf, self.color, self.rect)
            pygame.draw.rect(surf, BLACK, (self.rect.x+5,self.rect.y+5,30,15))

class RoadHazard:
    def __init__(self, lane, y, type=None):
        self.lane = lane
        self.x = LANES[lane]; self.y = y
        self.type = type if type else random.choice(["barrel","pothole"])
        self.rect = pygame.Rect(0,0,30,30)
        self.rect.center = (self.x, self.y)
        self.active = True
    def update(self, scroll): self.y += scroll; self.rect.centery = self.y; self.active = self.y < H+50
    def draw(self, surf, assets=None):
        assets = assets or {}
        img = assets.get(self.type)
        if img:
            _blit_center(surf, img, self.rect.center)
            return
        if self.type=="barrel":
            pygame.draw.rect(surf, (139,69,19), self.rect); pygame.draw.rect(surf, BLACK, self.rect,2)
        else:
            pygame.draw.ellipse(surf, (50,50,50), self.rect); pygame.draw.ellipse(surf, BLACK, self.rect,2)

class PowerUp:
    TYPES = ["nitro","shield","repair"]
    COLORS = {"nitro":ORANGE,"shield":(0,150,255),"repair":GREEN}
    LABELS = {"nitro":"N","shield":"S","repair":"R"}
    def __init__(self, lane, y, type=None):
        self.lane = lane; self.x = LANES[lane]; self.y = y
        self.type = type if type else random.choice(self.TYPES)
        self.rect = pygame.Rect(0,0,25,25); self.rect.center = (self.x, self.y)
        self.active = True; self.timer = 6*FPS
    def update(self, scroll):
        self.y += scroll; self.rect.centery = self.y; self.timer -= 1
        if self.y>H+50 or self.timer<=0: self.active=False
    def draw(self, surf, assets=None):
        assets = assets or {}
        img = assets.get(self.type)
        if img:
            _blit_center(surf, img, self.rect.center)
            return
        pygame.draw.rect(surf, self.COLORS[self.type], self.rect, border_radius=5)
        txt(surf, self.LABELS[self.type], 14, self.rect.centerx, self.rect.centery, BLACK, center=True)

class Coin:
    def __init__(self, lane, y):
        self.lane = lane; self.x = LANES[lane]; self.y = y
        self.value = random.choices([1,2,5], weights=[0.7,0.2,0.1], k=1)[0]
        self.rect = pygame.Rect(0,0,20,20); self.rect.center = (self.x, self.y)
        self.active = True
    def update(self, scroll): self.y += scroll; self.rect.centery = self.y; self.active = self.y<=H+50
    def draw(self, surf, assets=None):
        assets = assets or {}
        img = assets.get("coin")
        if img:
            _blit_center(surf, img, self.rect.center)
            txt(surf, str(self.value), 12, self.rect.centerx, self.rect.centery-10, BLACK, center=True)
            return
        pygame.draw.circle(surf, YELLOW, (int(self.x),int(self.y)), 10)
        pygame.draw.circle(surf, BLACK, (int(self.x),int(self.y)), 10, 2)
        txt(surf, str(self.value), 12, self.x, self.y-4, BLACK, center=True)

class RoadEvent:
    def __init__(self, lane, y, type):
        self.lane = lane; self.x = LANES[lane]; self.y = y
        self.type = type
        self.rect = pygame.Rect(0,0,LANE_W-10,30); self.rect.center = (self.x, self.y)
        self.active = True
    def update(self, scroll): self.y += scroll; self.rect.centery = self.y; self.active = self.y<=H+50
    def draw(self, surf, assets=None):
        assets = assets or {}
        img = assets.get(self.type)
        if img:
            _blit_center(surf, img, self.rect.center)
            return
        col = (0,255,200) if self.type=="boost" else (180,180,180)
        pygame.draw.rect(surf, col, self.rect)
        txt(surf, "BOOST" if self.type=="boost" else "SLOW", 12, self.rect.centerx, self.rect.centery-5, BLACK, center=True)

def run_game(screen, clock, settings, username, assets=None):
    if assets is None:
        assets = {}
    car_color_name = settings.get("car_color", "red")
    pcol = CAR_COLORS.get(car_color_name, (255, 0, 0))
    diff = settings["difficulty"]
    prm = DIFF[diff]
    player_key = f"player_{car_color_name}"
    player = Player(pcol, sprite_key=player_key)
    scroll = player.speed
    traffic, hazards, powerups, coins_list, events = [], [], [], [], []
    dist_px = 0
    meters = 0
    road_off = 0

    while True:
        dt = clock.tick(FPS)
        player.update()
        scroll = player.speed
        road_off = (road_off + scroll) % 40
        dist_px += scroll
        meters = dist_px // 10

        if meters >= TOTAL_DIST:
            result = {"score":player.score,"distance":meters,"coins":player.coins}
            return "win", result

        scale = 1 + meters/200
        tr = prm["traffic_rate"]*scale; or_ = prm["obstacle_rate"]*scale; hr = prm["hazard_rate"]*scale
        pr = prm["powerup_rate"]*scale; er = prm["event_rate"]*scale
        bs = prm["base_speed"] + 0.01*meters; max_s = prm["base_speed"]*prm["max_mul"]

        if random.random() < tr:
            lane = random.randint(0,2)
            if not any(c.lane==lane and c.y<50 for c in traffic):
                low = int(bs)
                high = int(min(max_s, bs + 3))
                sp = high if low > high else random.randint(low, high)
                traffic.append(TrafficCar(lane, sp))

        if random.random() < or_:
            lane = random.randint(0,2)
            if not any(h.lane==lane and abs(h.y+40)<100 for h in hazards):
                hazards.append(RoadHazard(lane, -40))

        if random.random() < hr:
            lane = random.randint(0,2)
            hazards.append(RoadHazard(lane, -40, "barrel"))

        if random.random() < pr:
            lane = random.randint(0,2)
            powerups.append(PowerUp(lane, -40))

        if random.random() < er:
            lane = random.randint(0,2)
            events.append(RoadEvent(lane, -40, random.choice(["boost","slow"])))

        if random.random() < 0.02:
            lane = random.randint(0,2)
            coins_list.append(Coin(lane, -30))

        for lst, spd in [(traffic,0),(hazards,scroll),(powerups,scroll),(coins_list,scroll),(events,scroll)]:
            if spd==0:
                for o in lst: o.update()
            else:
                for o in lst: o.update(spd)

        traffic[:] = [c for c in traffic if not c.off_screen()]
        hazards[:] = [h for h in hazards if h.active]
        powerups[:] = [p for p in powerups if p.active]
        coins_list[:] = [c for c in coins_list if c.active]
        events[:] = [e for e in events if e.active]

        player.rect.centerx = LANES[player.lane]
        player.rect.centery = player.y

        for car in traffic[:]:
            if player.rect.colliderect(car.rect):
                if not player.take_damage():
                    result = {"score":player.score,"distance":meters,"coins":player.coins}
                    return "game_over", result
                traffic.remove(car)
                break

        for haz in hazards[:]:
            if player.rect.colliderect(haz.rect):
                if not player.take_damage():
                    result = {"score":player.score,"distance":meters,"coins":player.coins}
                    return "game_over", result
                hazards.remove(haz)
                break

        for pu in powerups[:]:
            if player.rect.colliderect(pu.rect):
                if pu.type=="nitro": player.activate_nitro()
                elif pu.type=="shield": player.activate_shield()
                else: player.repair()
                player.score += 25
                powerups.remove(pu)

        for c in coins_list[:]:
            if player.rect.colliderect(c.rect):
                player.coins += c.value
                player.score += c.value*10
                player.speed += 0.1
                coins_list.remove(c)

        for ev in events[:]:
            if player.rect.colliderect(ev.rect):
                if ev.type=="boost": player.activate_nitro()
                else: player.speed = max(3, player.speed-2)
                events.remove(ev)

        player.score += int(scroll*0.1)
        player.dist = meters

        screen.fill(BLACK)
        road_r = pygame.Rect(ROAD_L, 0, 400, H)
        pygame.draw.rect(screen, (50,50,50), road_r)
        for i in range(1,3):
            lx = ROAD_L + i*LANE_W
            for y in range(-40, H, 40):
                if ((y+road_off)%40) < 20:
                    pygame.draw.line(screen, WHITE, (lx, y), (lx, y+10), 3)
        pygame.draw.line(screen, WHITE, (ROAD_L,0), (ROAD_L,H), 4)
        pygame.draw.line(screen, WHITE, (ROAD_R,0), (ROAD_R,H), 4)

        for c in traffic: c.draw(screen, assets)
        for h in hazards: h.draw(screen, assets)
        for p in powerups: p.draw(screen, assets)
        for c in coins_list: c.draw(screen, assets)
        for e in events: e.draw(screen, assets)
        player.draw(screen, assets)

        txt(screen, f"Coins: {player.coins}", 22, 10, 10, YELLOW)
        txt(screen, f"Score: {player.score}", 22, 10, 40, WHITE)
        txt(screen, f"Distance: {meters}m / {TOTAL_DIST}m", 22, 10, 70, WHITE)
        txt(screen, f"HP: {player.hp}", 22, 10, 100, RED)
        pstat = player.power_text()
        if pstat: txt(screen, pstat, 22, 10, 130, GREEN)

        for e in pygame.event.get():
            if e.type == pygame.QUIT: return "quit", {}
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_LEFT: player.move_left()
                elif e.key == pygame.K_RIGHT: player.move_right()
                elif e.key == pygame.K_ESCAPE: return "menu", {}
        pygame.display.flip()