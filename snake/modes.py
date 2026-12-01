import pygame
import random
from settings import COLS, ROWS

class BaseMode:
    def __init__(self):
        self.name = "Base"
        self.desc = ""
        self.foods = []
        self.walls = set()
        self.player_tiles = set()
        self.bot_tiles = set()

    def reset(self):
        self.foods = [(random.randint(1, COLS-2), random.randint(1, ROWS-2)) for _ in range(3)]
        self.player_tiles.clear()
        self.bot_tiles.clear()

    def update(self, player, bots):
        pass

    def draw(self, screen, cell):
        pass

class ClassicMode(BaseMode):
    def __init__(self):
        super().__init__()
        self.name = "Классика"
        self.desc = "Собирай еду, не врезайся в стены."
        self.walls = set()

    def reset(self):
        super().reset()
        self.foods = [(random.randint(1, COLS-2), random.randint(1, ROWS-2))]

class ArenaMode(BaseMode):
    def __init__(self):
        super().__init__()
        self.name = "Арена"
        self.desc = "Много еды и опасные препятствия."
        # Делаем нормальную арену с колоннами
        self.walls = set()
        for x in range(5, 10):
            self.walls.add((x, 8))
            self.walls.add((x, 15))
        for y in range(4, 12):
            self.walls.add((12, y))
            self.walls.add((20, y))

    def draw(self, screen, cell):
        for wx, wy in self.walls:
            pygame.draw.rect(screen, (100, 100, 100), (wx*cell, wy*cell, cell, cell))
            pygame.draw.rect(screen, (50, 50, 50), (wx*cell, wy*cell, cell, cell), 2)

class CaptureMode(BaseMode):
    def __init__(self):
        super().__init__()
        self.name = "Захват"
        self.desc = "Закрась как можно больше клеток!"

    def update(self, player, bots):
        for segment in player.body:
            self.player_tiles.add(segment)
        if bots:
            for bot in bots:
                for segment in bot.body:
                    self.bot_tiles.add(segment)

    def draw(self, screen, cell):
        # Рисуем захваченные территории
        for tx, ty in self.player_tiles:
            pygame.draw.rect(screen, (40, 80, 40), (tx*cell, ty*cell, cell, cell))
        for tx, ty in self.bot_tiles:
            pygame.draw.rect(screen, (80, 40, 40), (tx*cell, ty*cell, cell, cell))

class BattleMode(BaseMode):
    def __init__(self):
        super().__init__()
        self.name = "Битва"
        self.desc = "Выживи в битве с 3 ботами!"
        self.walls = set()