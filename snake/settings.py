import pygame

W, H = 1280, 720
FPS = 60
CELL = 32

# Темы для режимов
THEMES = {
    "classic": {"bg": (20, 25, 30), "grid": (30, 35, 40), "wall": (80, 80, 90)},
    "arena":   {"bg": (25, 20, 20), "grid": (35, 30, 30), "wall": (100, 80, 80)},
    "capture": {"bg": (15, 15, 15), "grid": (25, 25, 25), "wall": (60, 60, 60)},
    "battle":  {"bg": (25, 15, 25), "grid": (35, 25, 35), "wall": (80, 60, 80)},
}

# 6 Скинов с уникальными стилями
SKINS = [
    {"id": "classic", "name": "Классика", "price": 0, "style": "scale", "c1": (100, 255, 100), "c2": (70, 200, 90)},
    {"id": "fire", "name": "Огонь", "price": 80, "style": "fire", "c1": (255, 220, 50), "c2": (255, 50, 0)},
    {"id": "ocean", "name": "Океан", "price": 120, "style": "wave", "c1": (50, 200, 255), "c2": (20, 80, 200)},
    {"id": "gold", "name": "Золото", "price": 200, "style": "shine", "c1": (255, 255, 100), "c2": (200, 150, 0)},
    {"id": "neon", "name": "Неон", "price": 260, "style": "neon", "c1": (0, 255, 255), "c2": (255, 0, 255)},
    {"id": "rainbow", "name": "Радуга", "price": 350, "style": "rainbow", "c1": (255, 255, 255), "c2": (255, 255, 255)},
]

# Боты (7 характеров)
BOTS = [
    {"name": "Гадюка", "color": (255, 50, 50), "style": "stripes", "aggr": 1.0, "greed": 0.5},
    {"name": "Жадина", "color": (255, 200, 50), "style": "shine", "aggr": 0.2, "greed": 1.0},
    {"name": "Трус", "color": (150, 150, 255), "style": "wave", "aggr": 0.0, "greed": 0.3},
    {"name": "Тень", "color": (100, 100, 100), "style": "neon", "aggr": 0.5, "greed": 0.5},
    {"name": "Берсерк", "color": (255, 100, 0), "style": "fire", "aggr": 1.0, "greed": 0.1},
    {"name": "Новичок", "color": (100, 255, 100), "style": "scale", "aggr": 0.2, "greed": 0.2},
    {"name": "Стратег", "color": (200, 100, 255), "style": "stripes", "aggr": 0.6, "greed": 0.8},
]