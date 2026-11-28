import random
from settings import COLS, ROWS

class ClassicMode:
    """Обычная змейка на выживание."""
    def __init__(self):
        self.name = "Классика"
        self.desc = "Собирай еду, не врезайся в стены."
        self.foods = [(random.randint(1, COLS-2), random.randint(1, ROWS-2)) for _ in range(1)]
        self.bots = [] # Нет ботов

    def update(self, player):
        pass

    def draw(self, screen, cell):
        pass

class ArenaMode:
    """Замкнутая арена, много еды, но появляются стены."""
    def __init__(self):
        self.name = "Арена"
        self.desc = "Много еды, но появляются препятствия."
        self.foods = [(random.randint(2, COLS-3), random.randint(2, ROWS-3)) for _ in range(3)]
        self.walls = [(5, 5), (5, 6), (6, 5), (15, 15), (15, 16), (16, 15)]

    def update(self, player):
        pass

    def draw(self, screen, cell):
        # Рисуем стены
        for wx, wy in self.walls:
            screen.fill((100, 100, 100), (wx*cell, wy*cell, cell, cell))

class CaptureMode:
    """Захват территории: нужно закрасить больше клеток, чем бот."""
    def __init__(self):
        self.name = "Захват"
        self.desc = "Захвати больше клеток, чем враг."
        self.foods = []
        self.player_tiles = set()
        self.bot_tiles = set()

    def update(self, player, bot):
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
    """Королевская битва: игрок против 3 ботов."""
    def __init__(self):
        self.name = "Битва"
        self.desc = "Выживи в битве с 3 ботами."
        self.foods = [(10, 10), (20, 10), (10, 15)]
        self.bot_count = 3

    def update(self, player, bots):
        pass

    def draw(self, screen, cell):
        pass