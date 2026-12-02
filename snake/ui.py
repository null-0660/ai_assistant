import pygame
import json
import os
from settings import SKINS
from fx import draw_text

SAVE_FILE = os.path.join(os.path.dirname(__file__), "snake_save.json")

class Shop:
    def __init__(self):
        self.coins = 100
        self.equipped = 0
        self.unlocked = [0]
        self.load()

    def load(self):
        if os.path.exists(SAVE_FILE):
            try:
                with open(SAVE_FILE, "r") as f:
                    data = json.load(f)
                    self.coins = data.get("coins", 100)
                    self.equipped = data.get("equipped", 0)
                    self.unlocked = data.get("unlocked", [0])
            except: pass

    def save(self):
        with open(SAVE_FILE, "w") as f:
            json.dump({"coins": self.coins, "equipped": self.equipped, "unlocked": self.unlocked}, f)

    def buy_or_equip(self, idx):
        if idx in self.unlocked:
            self.equipped = idx
        elif self.coins >= SKINS[idx]["price"]:
            self.coins -= SKINS[idx]["price"]
            self.unlocked.append(idx)
            self.equipped = idx
        self.save()

def draw_gradient(surf, c1, c2):
    for y in range(surf.get_height()):
        t = y / surf.get_height()
        col = (int(c1[0] + (c2[0] - c1[0]) * t),
               int(c1[1] + (c2[1] - c1[1]) * t),
               int(c1[2] + (c2[2] - c1[2]) * t))
        pygame.draw.line(surf, col, (0, y), (surf.get_width(), y))

def draw_menu(surf, shop, menu_idx, time):
    draw_gradient(surf, (15, 20, 35), (5, 5, 15))
    
    # Заголовок с тенью
    draw_text(surf, "🐍 ЗМЕЙКА 2.0", 72, (640, 80), (100, 255, 100), "center", shadow=True)
    draw_text(surf, f"🪙 Монеты: {shop.coins}", 32, (1200, 30), (255, 215, 0), "topright", shadow=True)
    
    # 4 карточки режимов
    modes = ["Классика", "Арена", "Захват", "Битва"]
    descs = [
        "Собирай еду, не врезайся в стены.",
        "Препятствия и опасные углы.",
        "Закрашивай территорию.",
        "Королевская битва с ботами."
    ]
    
    for i, m in enumerate(modes):
        x = 640
        y = 220 + i * 100
        
        # Рамка
        rect = pygame.Rect(400, y - 40, 480, 80)
        if i == menu_idx:
            pygame.draw.rect(surf, (100, 200, 100), rect, 3, border_radius=10)
            pygame.draw.rect(surf, (40, 60, 40), rect, 0, border_radius=10)
        else:
            pygame.draw.rect(surf, (40, 40, 60), rect, 0, border_radius=10)
        
        col = (255, 255, 100) if i == menu_idx else (180, 180, 180)
        draw_text(surf, m, 36, (x, y - 20), col, "center", shadow=True)
        draw_text(surf, descs[i], 16, (x, y + 15), (150, 150, 150), "center")
    
    # Подсказки
    draw_text(surf, "↑ ↓ — выбор  |  ПРОБЕЛ — играть  |  S — магазин", 24, (640, 650), (200, 200, 200), "center", shadow=True)
    
    # Анимированная змейка внизу
    for i in range(8):
        x = 200 + i * 40 + (time * 30) % 800
        y = 690 + 15 * (i % 3 - 1)
        r = 12 - i // 3
        if r > 0:
            pygame.draw.circle(surf, (100, 255, 100), (int(x), int(y)), int(r))
            pygame.draw.circle(surf, (50, 150, 50), (int(x), int(y)), int(r), 2)

def draw_shop(surf, shop, shop_idx, time):
    draw_gradient(surf, (20, 25, 40), (5, 5, 15))
    draw_text(surf, "МАГАЗИН СКИНОВ", 48, (640, 50), (255, 200, 100), "center", shadow=True)
    draw_text(surf, f"🪙 {shop.coins}", 32, (1200, 30), (255, 215, 0), "topright", shadow=True)
    
    for i, skin in enumerate(SKINS):
        y = 150 + i * 80
        col = (255, 255, 100) if i == shop_idx else (150, 150, 150)
        
        if i == shop.equipped:
            status = "НАДЕТ"
            color = (100, 255, 100)
        elif i in shop.unlocked:
            status = "КУПЛЕН"
            color = (150, 200, 255)
        else:
            status = f"Цена: {skin['price']} 🪙"
            color = (255, 200, 100)
            
        # Рамка
        rect = pygame.Rect(400, y - 30, 480, 60)
        if i == shop_idx:
            pygame.draw.rect(surf, (100, 200, 100), rect, 3, border_radius=10)
        
        draw_text(surf, f"{skin['name']}", 32, (480, y), col, "left")
        draw_text(surf, status, 24, (720, y), color, "left")
        
        # Превью змейки
        if i == shop_idx:
            for j in range(5):
                px = 1200 + math.sin(time * 2 + j * 0.5) * 20
                py = y + j * 8 - 10
                pygame.draw.circle(surf, skin["c1"], (int(px), int(py)), 8 - j)
        
    draw_text(surf, "ENTER — Выбрать/Купить  |  ESC — Назад", 24, (640, 650), (200, 200, 200), "center")