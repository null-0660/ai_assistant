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
        self.bests = {}
        self.load()

    def load(self):
        if os.path.exists(SAVE_FILE):
            try:
                with open(SAVE_FILE, "r") as f:
                    data = json.load(f)
                    self.coins = data.get("coins", 100)
                    self.equipped = data.get("equipped", 0)
                    self.unlocked = data.get("unlocked", [0])
                    self.bests = data.get("bests", {})
            except: pass

    def save(self):
        with open(SAVE_FILE, "w") as f:
            json.dump({"coins": self.coins, "equipped": self.equipped, "unlocked": self.unlocked, "bests": self.bests}, f)

    def buy_or_equip(self, idx):
        if idx in self.unlocked:
            self.equipped = idx
        elif self.coins >= SKINS[idx]["price"]:
            self.coins -= SKINS[idx]["price"]
            self.unlocked.append(idx)
            self.equipped = idx
        self.save()

def draw_menu(surf, shop, menu_idx):
    surf.fill((20, 20, 30))
    draw_text(surf, "ЗМЕЙКА 2.0", 64, (640, 100), (100, 255, 100), "center", shadow=True)
    draw_text(surf, f"Монеты: {shop.coins}", 32, (1200, 30), (255, 215, 0), "topright")
    
    modes = ["Классика", "Арена", "Захват", "Битва"]
    for i, m in enumerate(modes):
        col = (255, 255, 100) if i == menu_idx else (150, 150, 150)
        draw_text(surf, m, 48, (640, 250 + i*80), col, "center")
        
    draw_text(surf, "Вверх/Вниз - выбор | ПРОБЕЛ - играть | S - магазин", 24, (640, 680), (200, 200, 200), "center")

def draw_shop(surf, shop, shop_idx):
    surf.fill((20, 25, 30))
    draw_text(surf, "МАГАЗИН СКИНОВ", 48, (640, 50), (255, 200, 100), "center")
    draw_text(surf, f"Монеты: {shop.coins}", 32, (1200, 30), (255, 215, 0), "topright")
    
    for i, skin in enumerate(SKINS):
        y = 150 + i*80
        col = (255, 255, 100) if i == shop_idx else (150, 150, 150)
        
        if i == shop.equipped:
            status = "(НАДЕТ)"
        elif i in shop.unlocked:
            status = "(КУПЛЕН)"
        else:
            status = f"Цена: {skin['price']}"
            
        draw_text(surf, f"{skin['name']}  {status}", 36, (640, y), col, "center")
        
    draw_text(surf, "ENTER - Выбрать/Купить | ESC - Назад", 24, (640, 650), (200, 200, 200), "center")