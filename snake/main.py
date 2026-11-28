import pygame
import sys
from settings import W, H, CELL, COLS, ROWS, FPS, BG, SKINS
from entities import Snake, Bot
from modes import ClassicMode, ArenaMode, CaptureMode, BattleMode
from ui import draw_text

pygame.init()
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("🐍 Змейка 2.0")
clock = pygame.time.Clock()

# Меню
MODES = [ClassicMode(), ArenaMode(), CaptureMode(), BattleMode()]
current_menu_idx = 0

def draw_menu():
    screen.fill(BG)
    draw_text(screen, "🐍 ЗМЕЙКА 2.0", 48, W//2, 80, (100, 255, 100))
    draw_text(screen, "↑ ↓ — выбор режима", 20, W//2, 140)

    for i, mode in enumerate(MODES):
        col = (255, 255, 100) if i == current_menu_idx else (150, 150, 150)
        draw_text(screen, f"{mode.name}", 32, W//2, 220 + i*60, col)
    
    draw_text(screen, MODES[current_menu_idx].desc, 20, W//2, 500, (200, 200, 200))
    draw_text(screen, "Нажми ПРОБЕЛ чтобы играть", 24, W//2, 550, (255, 255, 255))
    pygame.display.flip()

def start_game(mode):
    # Настройка игроков
    skin = SKINS[0]
    player = Snake(5, 5, skin["head"], skin["body"])
    
    bots = []
    if isinstance(mode, BattleMode):
        for i in range(3):
            bots.append(Bot(25, 5+i*5, (255, 50, 50), (150, 20, 20)))
    
    mode.foods = [(10, 10), (20, 15), (15, 20)]
    running = True
    game_over = False
    
    while running:
        clock.tick(FPS)
        dt = clock.tick(60) / 1000.0
        
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                running = False; sys.exit()
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE: return
                if not game_over:
                    if e.key == pygame.K_UP: player.change_dir("UP")
                    if e.key == pygame.K_DOWN: player.change_dir("DOWN")
                    if e.key == pygame.K_LEFT: player.change_dir("LEFT")
                    if e.key == pygame.K_RIGHT: player.change_dir("RIGHT")
                else:
                    if e.key == pygame.K_r: start_game(mode)

        # Обновление логики
        if not game_over:
            # Движение (каждые 10 кадров для плавности)
            if pygame.time.get_ticks() % 100 < 20:
                # Препятствия
                obstacles = set(mode.walls) if isinstance(mode, ArenaMode) else set()
                for bot in bots:
                    if bot.alive:
                        obstacles.update(bot.body[:-1])

                player.move(COLS, ROWS, obstacles)
                if player.eat(mode.foods): mode.foods.append((10, 18)) # Спавн еды
                
                # ИИ ботов
                for bot in bots:
                    if bot.alive:
                        bot.think(COLS, ROWS, mode.foods, obstacles)
                        bot.move(COLS, ROWS, obstacles)
                        bot.eat(mode.foods)

                if not player.alive: game_over = True
                
                # Режим захвата
                if isinstance(mode, CaptureMode):
                    mode.update(player, bots[0] if bots else None)

        # Отрисовка
        screen.fill(BG)
        # Сетка
        for x in range(0, W, CELL):
            pygame.draw.line(screen, (30,30,45), (x,0), (x,H))
        for y in range(0, H, CELL):
            pygame.draw.line(screen, (30,30,45), (0,y), (W,y))

        # Отрисовка режима (стены/захват)
        mode.draw(screen, CELL)

        # Еда
        for fx, fy in mode.foods:
            pygame.draw.circle(screen, (255,80,80), (fx*CELL+CELL//2, fy*CELL+CELL//2), CELL//2-2)

        # Змейки
        for i, (x, y) in enumerate(player.body):
            col = player.color_head if i == 0 else player.color_body
            pygame.draw.rect(screen, col, (x*CELL+2, y*CELL+2, CELL-4, CELL-4), border_radius=6)

        for bot in bots:
            for i, (x, y) in enumerate(bot.body):
                col = bot.color_head if i == 0 else bot.color_body
                pygame.draw.rect(screen, col, (x*CELL+2, y*CELL+2, CELL-4, CELL-4), border_radius=6)

        if game_over:
            overlay = pygame.Surface((W, H), pygame.SRCALPHA)
            overlay.fill((0,0,0,180))
            screen.blit(overlay, (0,0))
            draw_text(screen, "GAME OVER", 48, W//2, H//2 - 30, (255,100,100))
            draw_text(screen, "R — Рестарт   ESC — Меню", 24, W//2, H//2 + 30, (255,255,255))

        pygame.display.flip()

# Главный цикл
while True:
    clock.tick(FPS)
    draw_menu()
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            pygame.quit(); sys.exit()
        if e.type == pygame.KEYDOWN:
            if e.key == pygame.K_UP:
                current_menu_idx = (current_menu_idx - 1) % len(MODES)
            elif e.key == pygame.K_DOWN:
                current_menu_idx = (current_menu_idx + 1) % len(MODES)
            elif e.key == pygame.K_SPACE:
                start_game(MODES[current_menu_idx])