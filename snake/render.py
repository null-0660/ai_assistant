import pygame
import math
from fx import lerp_col
from settings import CELL

def draw_snake(surf, pts, skin, time, cam):
    # Рисуем с хвоста к голове для правильного перекрытия
    n = len(pts)
    for i in range(n-1, -1, -1):
        x, y = cam.apply(*pts[i])
        r = max(4, (n - i) / n * (CELL // 2 + 2))
        
        # Вычисление цвета
        if skin["id"] == "rainbow":
            col = (int(127+127*math.sin(time*5+i*0.5)), int(127+127*math.sin(time*5+i*0.5+2)), int(127+127*math.sin(time*5+i*0.5+4)))
        elif skin["id"] == "fire":
            t = i / n
            col = lerp_col(skin["c1"], skin["c2"], t)
        else:
            col = lerp_col(skin["c1"], skin["c2"], i/n)
            
        # Тело (круг)
        pygame.draw.circle(surf, col, (int(x), int(y)), int(r))
        
        # Блик
        if i > 0:
            pygame.draw.circle(surf, (255,255,255,100), (int(x-r/3), int(y-r/3)), int(r/3))
            
        # Голова
        if i == 0:
            pygame.draw.circle(surf, skin["c1"], (int(x), int(y)), int(r+2))
            pygame.draw.circle(surf, (0,0,0), (int(x + r/3), int(y - r/3)), 3)
            pygame.draw.circle(surf, (0,0,0), (int(x + r/3), int(y + r/3)), 3)

def draw_food(surf, x, y, time, cam):
    px, py = cam.apply(x * CELL + CELL//2, y * CELL + CELL//2)
    r = int(CELL // 2 * (0.8 + 0.1 * math.sin(time * 5)))
    pygame.draw.circle(surf, (255, 50, 50), (px, py), r)
    pygame.draw.circle(surf, (255, 200, 200), (px - r//3, py - r//3), r//3)

def make_tile(skin, size):
    s = pygame.Surface((size, size))
    s.fill((30, 30, 40))
    pygame.draw.rect(s, (40, 40, 50), (0, 0, size, size), 1)
    return s