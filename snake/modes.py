import pygame
import random
from settings import COLS, ROWS

class ClassicMode:
    def __init__(self):
        self.name = "Классика"
        self.desc = "Собирай еду, не врезайся в стены."
        self.foods = []
        self.walls = set()

    def update(self, player, bot=None):
        pass

    def draw(self, screen, cell):
        pass

class ArenaMode:
    def __init__(self):
        self.name = "Арена"
        self.desc = "Много еды и препятствия."
        self.foods = []
        self.walls = {(5, 5), (5, 6), (6, 5), (15, 15), (15, 16), (16, 15), (10, 10), (10, 11)}

    def update(self, player, bot=None):
        pass

    def draw(self, screen, cell):
        for wx, wy in self.walls:
            pygame.draw.rect(screen, (100, 100, 100), (wx*cell, wy*cell, cell, cell))

class CaptureMode:
    def __init__(self):
        self.name = "Захват"
        self.desc = "Закрась больше клеток, чем бот."
        self.foods = []
        self.walls = set()
        self.player_tiles = set()
        self.bot_tiles = set()

    def update(self, player, bot=None):
        for segment in player.body:
            self.player_tiles.add(segment)
        if bot:
            for segment in bot.body:
                self.bot_tiles.add(segment)

    def draw(self, screen, cell):
        for tx, ty in self.player_tiles:
            pygame.draw.rect(screen, (50, 100, 50), (tx*cell, ty*cell, cell, cell))
        for tx, ty in self.bot_tiles:
            pygame.draw.rect(screen, (100, 50, 50), (tx*cell, ty*cell, cell, cell))

class BattleMode:
    def __init__(self):
        self.name = "Битва"
        self.desc = "Выживи в битве с 3 ботами."
        self.foods = []
        self.walls = set()

    def update(self, player, bots=None):
        pass

    def draw(self, screen, cell):
        pass