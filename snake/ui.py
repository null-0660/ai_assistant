import pygame
import os
import json

DATA_FILE = os.path.join(os.path.dirname(__file__), "snake_data.json")

def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r") as f:
                return json.load(f)
        except: pass
    return {"highscore": 0, "coins": 100, "skin": 0} # Стартовые 100 монет

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f)

def draw_text(screen, text, size, x, y, color=(255, 255, 255)):
    font = pygame.font.SysFont("Arial", size, bold=True)
    surf = font.render(text, True, color)
    screen.blit(surf, (x - surf.get_width()//2, y))

class Shop:
    def __init__(self, skins):
        self.skins = skins
        data = load_data()
        self.selected = data.get("skin", 0)
        self.coins = data.get("coins", 100)
        
    def buy(self, idx):
        if self.selected == idx: return False
        if self.coins >= 50:
            self.selected = idx
            self.coins -= 50
            data = load_data()
            data["coins"] = self.coins
            data["skin"] = idx
            save_data(data)
            return True
        return False

    def add_coins(self, amount):
        self.coins += amount
        data = load_data()
        data["coins"] = self.coins
        save_data(data)