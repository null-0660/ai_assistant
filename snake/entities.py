import math
import pygame
from settings import CELL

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
        """Возвращает интерполированные пиксельные координаты сегментов."""
        pts = []
        t = self.move_timer / self.move_delay
        hx, hy = self.body[0]
        dx, dy = DIRS[self.dir]
        
        # Голова (интерполяция от текущей к следующей клетке)
        px = (hx - dx + dx * t) * CELL + CELL//2
        py = (hy - dy + dy * t) * CELL + CELL//2
        pts.append((px, py))

        # Тело
        for i in range(1, len(self.body)):
            bx, by = self.body[i]
            pts.append((bx * CELL + CELL//2, by * CELL + CELL//2))
        return pts