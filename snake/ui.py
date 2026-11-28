import pygame
import os
import json

HIGHSCORE_FILE = "snake_data.json"

def load_data():
    if os.path.exists(HIGHSCORE_FILE):
        try:
            with open(HIGHSCORE_FILE, "r") as f:
                return json.load(f)
        except: pass
    return {"highscore": 0, "coins": 0, "skin": 0}

def save_data(data):
    with open(HIGHSCORE_FILE, "w") as f:
        json.dump(data, f)

def draw_text(screen, text, size, x, y, color=(255, 255, 255)):
    font = pygame.font.SysFont("Arial", size, bold=True)
    surf = font.render(text, True, color)
    screen.blit(surf, (x - surf.get_width()//2, y))

class Shop:
    def __init__(self, skins):
        self.skins = skins
        self.selected = load_data().get("skin", 0)
        self.coins = load_data().get("coins", 0)
        
    def buy(self, idx):
        if self.selected == idx: return
        if self.coins >= 100: # Цена 100 монет
            self.selected = idx
            self.coins -= 100
            data = load_data()
            data["coins"] = self.coins
            data["skin"] = idx
            save_data(data)

    def add_coins(self, amount):
        self.coins += amount
        data = load_data()
        data["coins"] = self.coins
        save_data(data)