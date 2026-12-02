import pygame
import math
import random

pygame.font.init()

def lerp_col(c1, c2, t):
    return (int(c1[0] + (c2[0] - c1[0]) * t),
            int(c1[1] + (c2[1] - c1[1]) * t),
            int(c1[2] + (c2[2] - c1[2]) * t))

def draw_text(surf, text, size, pos, color=(255,255,255), anchor="topleft", shadow=False):
    font = pygame.font.SysFont("Arial", size, bold=True)
    img = font.render(text, True, color)
    rect = img.get_rect(**{anchor: pos})
    if shadow:
        sh = font.render(text, True, (0,0,0))
        surf.blit(sh, (rect.x + 2, rect.y + 2))
    surf.blit(img, rect)

class Camera:
    def __init__(self, target_rect, screen_w, screen_h):
        self.offset_x = 0
        self.offset_y = 0
        self.sw, self.sh = screen_w, screen_h
        self.shake_t = 0
        self.shake_int = 0

    def update(self, target_x, target_y, map_w, map_h):
        if map_w * 32 < self.sw:
            self.offset_x = (self.sw - map_w * 32) // 2
        else:
            self.offset_x += (self.sw // 2 - target_x - self.offset_x) * 0.1

        if map_h * 32 < self.sh:
            self.offset_y = (self.sh - map_h * 32) // 2
        else:
            self.offset_y += (self.sh // 2 - target_y - self.offset_y) * 0.1

        if self.shake_t > 0:
            self.shake_t -= 1
            self.offset_x += random.randint(-self.shake_int, self.shake_int)
            self.offset_y += random.randint(-self.shake_int, self.shake_int)

    def apply(self, x, y):
        return int(x + self.offset_x), int(y + self.offset_y)

class Particles:
    def __init__(self):
        self.parts = []

    def add(self, x, y, color, speed, life, kind="dot", size=4):
        angle = random.uniform(0, math.pi * 2)
        self.parts.append({
            "x": x, "y": y,
            "vx": math.cos(angle) * speed, "vy": math.sin(angle) * speed,
            "color": color, "life": life, "max_life": life, "kind": kind, "size": size
        })

    def burst(self, x, y, color, count=20):
        for _ in range(count):
            self.add(x, y, color, random.uniform(50, 200), random.uniform(0.3, 0.8), size=random.randint(2, 6))

    def update(self, dt):
        for p in self.parts:
            p["x"] += p["vx"] * dt
            p["y"] += p["vy"] * dt
            p["vy"] += 100 * dt
            p["life"] -= dt
        self.parts = [p for p in self.parts if p["life"] > 0]

    def draw(self, surf, cam):
        for p in self.parts:
            alpha = int(255 * (p["life"] / p["max_life"]))
            sx, sy = cam.apply(p["x"], p["y"])
            if p["kind"] == "dot":
                pygame.draw.circle(surf, p["color"], (sx, sy), max(1, p["size"] * alpha // 255))