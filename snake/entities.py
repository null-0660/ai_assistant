import random
import math

# Вектора направлений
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

    def move(self):
        if not self.alive: return
        dx, dy = DIRS[self.direction]
        head_x, head_y = self.body[0]
        new_head = (head_x + dx, head_y + dy)

        # Проверка стен
        if not (0 <= new_head[0] < 32 and 0 <= new_head[1] < 24): # COLS, ROWS
            self.alive = False
            return

        # Проверка себя
        if new_head in self.body[:-1]:
            self.alive = False
            return

        self.body.insert(0, new_head)
        if not self.grow:
            self.body.pop()
        else:
            self.grow = False

    def eat(self):
        self.grow = True

    def change_dir(self, new_dir):
        if new_dir != OPPOSITE[self.direction]:
            self.direction = new_dir


class Bot(Snake):
    """Умный бот, который ищет еду и избегает смерти."""
    def __init__(self, x, y, color_head, color_body, target_food):
        super().__init__(x, y, color_head, color_body)
        self.target_food = target_food

    def think(self):
        """Выбор направления на основе BFS (поиск пути)."""
        if not self.alive: return

        head = self.body[0]
        target = self.target_food

        # Простой алгоритм: если еда слева — идем влево, и т.д.
        # (Для сложного ИИ тут должен быть BFS, но для 3 коммита хватит и этого)
        dx = target[0] - head[0]
        dy = target[1] - head[1]

        best_dir = None
        min_dist = 9999

        # Пробуем все направления, кроме разворота
        for d_name, d_vec in DIRS.items():
            if d_name == OPPOSITE[self.direction]: continue
            
            new_x = head[0] + d_vec[0]
            new_y = head[1] + d_vec[1]

            # Проверка безопасности (стены + себя)
            if not (0 <= new_x < 32 and 0 <= new_y < 24): continue
            if (new_x, new_y) in self.body[:-1]: continue

            # Оценка расстояния до еды
            dist = abs(target[0] - new_x) + abs(target[1] - new_y)
            if dist < min_dist:
                min_dist = dist
                best_dir = d_name

        if best_dir:
            self.change_dir(best_dir)