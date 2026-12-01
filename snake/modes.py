import pygame
import random
import math
from settings import CELL, THEMES, SKINS
from entities import Snake, DIRS
from fx import Camera, Particles
from render import draw_snake, draw_food, make_tile

class World:
    def __init__(self, skin, cols, rows):
        self.skin = skin
        self.cols = cols
        self.rows = rows
        self.snakes = []
        self.foods = []
        self.walls = set()
        self.player = None
        self.cam = Camera(None, 1280, 720)
        self.fx = Particles()
        self.time = 0
        self.over = False
        self.tile = make_tile(skin, CELL)

    def place_snake(self, s, x, y, dir="RIGHT"):
        s.body = [(x, y), (x-1, y), (x-2, y)]
        s.dir = dir
        s.alive = True
        if s not in self.snakes: self.snakes.append(s)

    def spawn_food(self):
        while True:
            x = random.randint(1, self.cols-2)
            y = random.randint(1, self.rows-2)
            if (x, y) not in self.walls and (x,y) not in [s.body[0] for s in self.snakes]:
                self.foods.append((x, y))
                break

    def update(self, dt):
        self.time += dt
        self.fx.update(dt)
        
        if self.player and self.player.alive:
            hx, hy = self.player.body[0]
            self.cam.update(hx*CELL, hy*CELL, self.cols, self.rows)

        for s in self.snakes:
            s.update(dt)
            if not s.alive: continue
            
            # Стены
            if s.body[0] in self.walls or not (0 <= s.body[0][0] < self.cols and 0 <= s.body[0][1] < self.rows):
                s.alive = False
                self.fx.add(s.body[0][0]*CELL, s.body[0][1]*CELL, (255,0,0), 200, 1.0, size=8)
                if s == self.player: self.cam.shake_t = 15; self.cam.shake_int = 10
                continue

            # Еда
            if s.body[0] in self.foods:
                self.foods.remove(s.body[0])
                s.grow += 2
                self.spawn_food()
                self.fx.add(s.body[0][0]*CELL, s.body[0][1]*CELL, (255,200,0), 150, 0.5, size=5)

    def draw(self, surf):
        surf.fill(THEMES["classic"]["bg"])
        
        # Пол (только видимые тайлы)
        start_c = max(0, int(-self.cam.offset_x // CELL))
        end_c = min(self.cols, int((-self.cam.offset_x + 1280) // CELL + 1))
        start_r = max(0, int(-self.cam.offset_y // CELL))
        end_r = min(self.rows, int((-self.cam.offset_y + 720) // CELL + 1))

        for r in range(start_r, end_r):
            for c in range(start_c, end_c):
                sx, sy = self.cam.apply(c*CELL, r*CELL)
                surf.blit(self.tile, (sx, sy))

        # Стены
        for wx, wy in self.walls:
            sx, sy = self.cam.apply(wx*CELL, wy*CELL)
            pygame.draw.rect(surf, (80,80,90), (sx, sy, CELL, CELL))
            pygame.draw.rect(surf, (50,50,60), (sx, sy, CELL, CELL), 2)

        # Еда
        for f in self.foods:
            draw_food(surf, f[0], f[1], self.time, self.cam)

        # Змейки
        for s in self.snakes:
            if s.alive:
                pts = s.get_screen_points()
                draw_snake(surf, pts, s.skin, self.time, self.cam)

        self.fx.draw(surf, self.cam)


class ClassicWorld(World):
    def __init__(self, skin):
        super().__init__(skin, 40, 22)
        for x in range(self.cols):
            self.walls.add((x, 0)); self.walls.add((x, self.rows-1))
        for y in range(self.rows):
            self.walls.add((0, y)); self.walls.add((self.cols-1, y))
            
        self.player = Snake(10, 10, self.skin)
        self.place_snake(self.player, 10, 10)
        for _ in range(5): self.spawn_food()

class ArenaWorld(World):
    def __init__(self, skin):
        super().__init__(skin, 60, 40) # Чуть больше для камеры
        # Генерация стен
        for _ in range(15):
            wx = random.randint(5, self.cols-10)
            wy = random.randint(5, self.rows-10)
            for i in range(random.randint(3, 8)):
                self.walls.add((wx+i, wy))
                
        self.player = Snake(10, 10, self.skin)
        self.place_snake(self.player, 10, 10)
        for _ in range(10): self.spawn_food()

MODES = [ClassicWorld, ArenaWorld]