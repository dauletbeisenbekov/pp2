import pygame
import random
from enum import Enum

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

class FoodType(Enum):
    NORMAL = 1
    WEIGHTED = 2
    DISAPPEARING = 3
    POISON = 4

class PowerUpType(Enum):
    SPEED_BOOST = 1
    SLOW_MOTION = 2
    SHIELD = 3

class Snake:
    def __init__(self, start_pos, block_size):
        self.body = [start_pos]
        self.direction = RIGHT
        self.grow_flag = False
        self.block_size = block_size

    def move(self):
        head = self.body[0]
        new_head = (head[0] + self.direction[0] * self.block_size,
                    head[1] + self.direction[1] * self.block_size)
        self.body.insert(0, new_head)
        if not self.grow_flag:
            self.body.pop()
        else:
            self.grow_flag = False
        return new_head

    def grow(self):
        self.grow_flag = True

    def shrink(self, segments=2):
        for _ in range(segments):
            if len(self.body) > 1:
                self.body.pop()
        return len(self.body) > 1

    def check_self_collision(self):
        return self.body[0] in self.body[1:]

    def head(self):
        return self.body[0]

class Food:
    def __init__(self, pos, food_type, points, spawn_time):
        self.pos = pos
        self.type = food_type
        self.points = points
        self.spawn_time = spawn_time
        self.lifetime = random.randint(5, 10)

    def is_expired(self, current_time):
        if self.type == FoodType.DISAPPEARING:
            return current_time - self.spawn_time > self.lifetime * 1000
        return False

class PowerUp:
    def __init__(self, pos, ptype, spawn_time):
        self.pos = pos
        self.type = ptype
        self.spawn_time = spawn_time
        self.duration = 5000
        self.field_timeout = 8000

    def is_field_expired(self, current_time):
        return current_time - self.spawn_time > self.field_timeout

class Obstacle:
    def __init__(self, pos):
        self.pos = pos

class Game:
    def __init__(self, width, height, block_size, settings, eat_sound=None):
        self.width = width
        self.height = height
        self.block_size = block_size
        self.settings = settings
        self.eat_sound = eat_sound
        self.cols = width // block_size
        self.rows = height // block_size

        start_x = (self.cols // 2) * block_size
        start_y = (self.rows // 2) * block_size
        self.snake = Snake((start_x, start_y), block_size)

        self.obstacles = []
        self.food = None
        self.power_up = None
        self.score = 0
        self.level = 1
        self.food_eaten = 0
        self.FOOD_PER_LEVEL = 4

        self.active_shield = False
        self.speed_modifier = 1.0
        self.power_up_start = 0
        self.power_up_duration = 0
        self.running = True

    def reset(self):
        self.__init__(self.width, self.height, self.block_size, self.settings, self.eat_sound)

    def get_random_free_cell(self, exclude_head=True):
        occupied = set()
        for seg in self.snake.body:
            occupied.add(seg)
        for obs in self.obstacles:
            occupied.add(obs.pos)
        if self.food:
            occupied.add(self.food.pos)
        if self.power_up:
            occupied.add(self.power_up.pos)

        free = []
        for x in range(0, self.width, self.block_size):
            for y in range(0, self.height, self.block_size):
                if (x, y) not in occupied:
                    free.append((x, y))
        if not free:
            return None
        return random.choice(free)

    def spawn_food(self):
        pos = self.get_random_free_cell()
        if pos is None:
            return
        r = random.random()
        if r < 0.4:
            ftype = FoodType.NORMAL
            points = 10
        elif r < 0.7:
            ftype = FoodType.WEIGHTED
            points = random.choice([20, 30])
        elif r < 0.85:
            ftype = FoodType.DISAPPEARING
            points = 15
        else:
            ftype = FoodType.POISON
            points = 0
        self.food = Food(pos, ftype, points, pygame.time.get_ticks())

    def spawn_power_up(self):
        if self.power_up is not None:
            return
        pos = self.get_random_free_cell()
        if pos is None:
            return
        ptype = random.choice(list(PowerUpType))
        self.power_up = PowerUp(pos, ptype, pygame.time.get_ticks())

    def place_obstacles(self):
        self.obstacles.clear()
        if self.level < 3:
            return
        num = self.level * 2
        cells = [(x, y) for x in range(0, self.width, self.block_size)
                        for y in range(0, self.height, self.block_size)]
        random.shuffle(cells)
        snake_head = self.snake.head()
        placed = 0
        for cell in cells:
            if placed >= num:
                break
            if cell == snake_head or cell in self.snake.body:
                continue
            if self.food and cell == self.food.pos:
                continue
            self.obstacles.append(Obstacle(cell))
            if not self._is_reachable():
                self.obstacles.pop()
                continue
            placed += 1

    def _is_reachable(self):
        head = self.snake.head()
        if head in [obs.pos for obs in self.obstacles]:
            return False
        visited = set()
        queue = [head]
        visited.add(head)
        all_cells = {(x, y) for x in range(0, self.width, self.block_size)
                            for y in range(0, self.height, self.block_size)}
        while queue:
            current = queue.pop(0)
            for dx, dy in [UP, DOWN, LEFT, RIGHT]:
                nx, ny = current[0] + dx * self.block_size, current[1] + dy * self.block_size
                if (nx, ny) in all_cells:
                    if (nx, ny) not in visited:
                        if (nx, ny) not in [obs.pos for obs in self.obstacles]:
                            visited.add((nx, ny))
                            queue.append((nx, ny))
        return len(visited) > 1

    def handle_collisions(self):
        head = self.snake.head()
        if head[0] < 0 or head[0] >= self.width or head[1] < 0 or head[1] >= self.height:
            if self.active_shield:
                self.active_shield = False
                self._shield_used = True
                return False
            return True

        if self.snake.check_self_collision():
            if self.active_shield:
                self.active_shield = False
                self._shield_used = True
                return False
            return True

        for obs in self.obstacles:
            if head == obs.pos:
                if self.active_shield:
                    self.active_shield = False
                    self._shield_used = True
                    return False
                return True
        return False

    def update(self):
        if not self.running:
            return True

        current_time = pygame.time.get_ticks()

        if self.power_up_start != 0:
            if current_time - self.power_up_start > self.power_up_duration:
                self.speed_modifier = 1.0
                self.power_up_start = 0

        self.snake.move()
        self._shield_used = False

        head = self.snake.head()

        if self.food and head == self.food.pos:
            if self.food.type == FoodType.POISON:
                alive = self.snake.shrink(2)
                if not alive:
                    return True
            else:
                self.score += self.food.points
                self.snake.grow()
                self.food_eaten += 1
                if self.food_eaten % self.FOOD_PER_LEVEL == 0:
                    self.level += 1
                    self.place_obstacles()
                if self.eat_sound:
                    self.eat_sound.play()
            self.food = None
            self.spawn_food()

        if self.power_up and head == self.power_up.pos:
            ptype = self.power_up.type
            if ptype == PowerUpType.SPEED_BOOST:
                self.speed_modifier = 1.5
                self.power_up_start = current_time
                self.power_up_duration = 5000
            elif ptype == PowerUpType.SLOW_MOTION:
                self.speed_modifier = 0.5
                self.power_up_start = current_time
                self.power_up_duration = 5000
            elif ptype == PowerUpType.SHIELD:
                self.active_shield = True
            self.power_up = None

        if self.food and self.food.is_expired(current_time):
            self.food = None
            self.spawn_food()

        if self.power_up and self.power_up.is_field_expired(current_time):
            self.power_up = None

        if self.handle_collisions():
            return True

        return False

    def draw(self, screen):
        screen.fill((0, 0, 0))
        if self.settings["grid_overlay"]:
            for x in range(0, self.width, self.block_size):
                pygame.draw.line(screen, (40, 40, 40), (x, 0), (x, self.height))
            for y in range(0, self.height, self.block_size):
                pygame.draw.line(screen, (40, 40, 40), (0, y), (self.width, y))

        for obs in self.obstacles:
            pygame.draw.rect(screen, (100, 100, 100), (obs.pos[0], obs.pos[1], self.block_size, self.block_size))

        if self.food:
            color = (0, 255, 0)
            if self.food.type == FoodType.WEIGHTED:
                color = (255, 255, 0)
            elif self.food.type == FoodType.DISAPPEARING:
                color = (0, 255, 255)
            elif self.food.type == FoodType.POISON:
                color = (139, 0, 0)
            pygame.draw.rect(screen, color, (self.food.pos[0], self.food.pos[1], self.block_size, self.block_size))

        if self.power_up:
            if self.power_up.type == PowerUpType.SPEED_BOOST:
                color = (255, 165, 0)
            elif self.power_up.type == PowerUpType.SLOW_MOTION:
                color = (0, 0, 255)
            elif self.power_up.type == PowerUpType.SHIELD:
                color = (192, 192, 192)
            pygame.draw.rect(screen, color, (self.power_up.pos[0], self.power_up.pos[1], self.block_size, self.block_size))

        for idx, seg in enumerate(self.snake.body):
            pygame.draw.rect(screen, self.settings["snake_color"], (seg[0], seg[1], self.block_size, self.block_size))
            if idx == 0:
                pygame.draw.rect(screen, (255, 255, 255), (seg[0], seg[1], self.block_size, self.block_size), 2)