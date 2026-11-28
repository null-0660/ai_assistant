import pygame
import sys
from settings import W, H, CELL, COLS, ROWS, FPS, BG, SKINS
from entities import Snake, Bot
from ui import draw_text

pygame.init()
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("🐍 Змейка 2.0")
clock = pygame.time.Clock()

# Создаем игроков
skin = SKINS[0]
player = Snake(10, 10, skin["head"], skin["body"])
food = (20, 12)

def draw():
    screen.fill(BG)
    # Сетка
    for x in range(0, W, CELL):
        pygame.draw.line(screen, (30,30,45), (x,0), (x,H))
    for y in range(0, H, CELL):
        pygame.draw.line(screen, (30,30,45), (0,y), (W,y))
    
    # Еда
    pygame.draw.circle(screen, (255,80,80), (food[0]*CELL+CELL//2, food[1]*CELL+CELL//2), CELL//2-2)
    
    # Змейка
    for i, (x, y) in enumerate(player.body):
        col = player.color_head if i == 0 else player.color_body
        pygame.draw.rect(screen, col, (x*CELL+2, y*CELL+2, CELL-4, CELL-4), border_radius=6)

    draw_text(screen, "Нажми ПРОБЕЛ чтобы двигаться", 24, W//2, 50)
    pygame.display.flip()

running = True
while running:
    clock.tick(FPS)
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            running = False
        if e.type == pygame.KEYDOWN:
            if e.key == pygame.K_UP: player.change_dir("UP")
            if e.key == pygame.K_DOWN: player.change_dir("DOWN")
            if e.key == pygame.K_LEFT: player.change_dir("LEFT")
            if e.key == pygame.K_RIGHT: player.change_dir("RIGHT")

    # Автоматическое движение (каждые 10 кадров)
    if pygame.time.get_ticks() % 100 < 20:
        player.move()
        if player.body[0] == food:
            player.eat()
            food = (20, 15) # Заглушка

    draw()

pygame.quit()
sys.exit()