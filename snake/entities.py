import random
import math
from collections import deque

DIRS = {"UP": (0, -1), "DOWN": (0, 1), "LEFT": (-1, 0), "RIGHT": (1, 0)}
OPPOSITE = {"UP": "DOWN", "DOWN": "UP", "LEFT": "RIGHT", "RIGHT": "LEFT"}

class Snake:
    def __init__(self, x, y, color_head, color_body):
        self.body = [(x, y), (x-1, y), (x-2, y)]
        self.direction = "RIGHT"
        self.grow = False
        self.alive = True
        self.color_head = color_head
        self.color_body = color_body

    def move(self, COLS, ROWS, obstacles):
        if not self.alive: return
        dx, dy = DIRS[self.direction]
        head_x, head_y = self.body[0]
        new_head = (head_x + dx, head_y + dy)

        if not (0 <= new_head[0] < COLS and 0 <= new_head[1] < ROWS):
            self.alive = False; return
        if new_head in self.body[:-1] or new_head in obstacles:
            self.alive = False; return

        self.body.insert(0, new_head)
        if not self.grow: self.body.pop()
        else: self.grow = False

    def eat(self, food_list):
        head = self.body[0]
        if head in food_list:
            food_list.remove(head)
            self.grow = True
            return True
        return False

    def change_dir(self, new_dir):
        if new_dir != OPPOSITE[self.direction]:
            self.direction = new_dir


class Bot(Snake):
    def __init__(self, x, y, color_head, color_body):
        super().__init__(x, y, color_head, color_body)

    def think(self, COLS, ROWS, foods, obstacles):
        """Умный ИИ с BFS: ищет путь к ближайшей еде, избегая препятствий."""
        if not self.alive or not foods: return

        head = self.body[0]
        # Ищем ближайшую еду
        target = min(foods, key=lambda f: abs(f[0]-head[0]) + abs(f[1]-head[1]))

        # BFS
        queue = deque([(head, [])])
        visited = set([head])

        while queue:
            (cx, cy), path = queue.popleft()
            if (cx, cy) == target:
                if path:
                    next_step = path[0]
                    dx = next_step[0] - head[0]
                    dy = next_step[1] - head[1]
                    for d_name, (ddx, ddy) in DIRS.items():
                        if (ddx, ddy) == (dx, dy):
                            self.change_dir(d_name)
                            return

            for d_name, (dx, dy) in DIRS.items():
                nx, ny = cx + dx, cy + dy
                if (nx, ny) in visited: continue
                if not (0 <= nx < COLS and 0 <= ny < ROWS): continue
                
                # Не врезаемся в себя и препятствия
                if (nx, ny) in self.body[:-1] or (nx, ny) in obstacles: continue

                # Ограничиваем глубину поиска для скорости
                if len(path) > 15: continue

                visited.add((nx, ny))
                queue.append(((nx, ny), path + [(nx, ny)]))

        # Если путь не найден — идем в случайную безопасную сторону
        safe_dirs = []
        for d_name, (dx, dy) in DIRS.items():
            if d_name == OPPOSITE[self.direction]: continue
            nx, ny = head[0] + dx, head[1] + dy
            if 0 <= nx < COLS and 0 <= ny < ROWS and (nx, ny) not in self.body[:-1] and (nx, ny) not in obstacles:
                safe_dirs.append(d_name)
        if safe_dirs:
            self.change_dir(random.choice(safe_dirs))