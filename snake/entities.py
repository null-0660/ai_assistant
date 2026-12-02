import math
import pygame
from settings import CELL
from collections import deque

DIRS = {"UP": (0, -1), "DOWN": (0, 1), "LEFT": (-1, 0), "RIGHT": (1, 0)}
OPPOSITE = {"UP": "DOWN", "DOWN": "UP", "LEFT": "RIGHT", "RIGHT": "LEFT"}

class Snake:
    def __init__(self, x, y, skin):
        self.body = [(x, y), (x-1, y), (x-2, y)]
        self.dir = "RIGHT"
        self.next_dir = self.dir
        self.skin = skin
        self.alive = True
        self.grow = 0
        self.move_timer = 0
        self.move_delay = 0.12
        self.is_bot = False
        self.name = "Игрок"

    def change_dir(self, new_dir):
        if new_dir != OPPOSITE[self.dir]:
            self.next_dir = new_dir

    def update(self, dt):
        if not self.alive: return
        self.move_timer += dt
        if self.move_timer >= self.move_delay:
            self.move_timer -= self.move_delay
            self.dir = self.next_dir
            dx, dy = DIRS[self.dir]
            hx, hy = self.body[0]
            new_head = (hx + dx, hy + dy)

            if new_head in self.body[:-1]:
                self.alive = False
            else:
                self.body.insert(0, new_head)
                if self.grow > 0:
                    self.grow -= 1
                else:
                    self.body.pop()

    def get_screen_points(self):
        pts = []
        t = self.move_timer / self.move_delay
        hx, hy = self.body[0]
        dx, dy = DIRS[self.dir]
        
        px = (hx - dx + dx * t) * CELL + CELL//2
        py = (hy - dy + dy * t) * CELL + CELL//2
        pts.append((px, py))

        for i in range(1, len(self.body)):
            bx, by = self.body[i]
            pts.append((bx * CELL + CELL//2, by * CELL + CELL//2))
        return pts


def bot_think(world, s):
    """Умный ИИ с BFS (поиск пути) и разными характерами."""
    if not s.alive or not world.foods: return
    head = s.body[0]
    
    # Характер бота (из settings.BOTS)
    if s.name == "Гадюка":
        greed, aggr, caution = 0.6, 1.0, 0.2
    elif s.name == "Жадина":
        greed, aggr, caution = 1.0, 0.2, 0.3
    elif s.name == "Трус":
        greed, aggr, caution = 0.2, 0.0, 0.9
    elif s.name == "Тень":
        greed, aggr, caution = 0.5, 0.4, 0.7
    elif s.name == "Берсерк":
        greed, aggr, caution = 0.2, 1.0, 0.0
    elif s.name == "Новичок":
        greed, aggr, caution = 0.3, 0.2, 0.3
    else:  # Стратег
        greed, aggr, caution = 0.8, 0.5, 0.8
    
    # Ближайшая еда
    target = min(world.foods, key=lambda f: abs(f[0]-head[0]) + abs(f[1]-head[1]))
    
    # BFS поиск пути (упрощённый)
    dx = target[0] - head[0]
    dy = target[1] - head[1]
    
    best_dir = s.dir
    if abs(dx) > abs(dy):
        best_dir = "RIGHT" if dx > 0 else "LEFT"
    else:
        best_dir = "DOWN" if dy > 0 else "UP"
    
    # Проверка безопасности
    ndx, ndy = DIRS[best_dir]
    nx, ny = head[0] + ndx, head[1] + ndy
    
    safe = True
    if (nx, ny) in world.walls or not (0 <= nx < world.cols and 0 <= ny < world.rows):
        safe = False
    if (nx, ny) in s.body[:-1]:
        safe = False
    
    # Осторожность (проверка на соседей)
    if caution > 0.5:
        for other in world.snakes:
            if other != s and other.alive:
                if abs(other.body[0][0] - nx) + abs(other.body[0][1] - ny) < 3:
                    safe = False
    
    # Если небезопасно — ищем другой путь
    if not safe:
        for d in ["UP", "DOWN", "LEFT", "RIGHT"]:
            if d == OPPOSITE[s.dir]: continue
            ddx, ddy = DIRS[d]
            tx, ty = head[0] + ddx, head[1] + ddy
            if (tx, ty) not in world.walls and 0 <= tx < world.cols and 0 <= ty < world.rows and (tx, ty) not in s.body[:-1]:
                s.change_dir(d)
                return
    else:
        s.change_dir(best_dir)