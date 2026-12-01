import pygame
import os
import json

# Файл сохранения
DATA_FILE = os.path.join(os.path.dirname(__file__), "snake_data.json")

def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r") as f:
                data = json.load(f)
                # Проверка, что скин существует
                if data.get("skin", 0) >= 4: data["skin"] = 0
                return data
        except: pass
    return {"highscore": 0, "coins": 100, "skin": 0, "unlocked": [0]}

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f)

def draw_text(screen, text, size, x, y, color=(255, 255, 255)):
    font = pygame.font.SysFont("Arial", size, bold=True)
    surf = font.render(text, True, color)
    screen.blit(surf, (x - surf.get_width()//2, y))

class Shop:
    def __init__(self):
        self.data = load_data()
        self.selected = 0  # Выбранный в меню скин

    @property
    def coins(self):
        return self.data.get("coins", 0)

    @property
    def current_skin(self):
        return self.data.get("skin", 0)

    def buy_or_equip(self):
        unlocked = self.data.get("unlocked", [0])
        
        # Если уже куплен — надеваем
        if self.selected in unlocked:
            self.data["skin"] = self.selected
            save_data(self.data)
            return "Надето!"
        
        # Если не куплен — пытаемся купить
        if self.coins >= 50:
            self.data["coins"] -= 50
            unlocked.append(self.selected)
            self.data["unlocked"] = unlocked
            self.data["skin"] = self.selected
            save_data(self.data)
            return "Куплено!"
        
        return "Не хватает монет!"

    def add_coins(self, amount):
        self.data["coins"] += amount
        save_data(self.data)