import pygame
import sys
import math
import random
from settings import W, H, CELL, COLS, ROWS, FPS, BG, SKINS
from entities import Snake, Bot
from modes import ClassicMode, ArenaMode, CaptureMode, BattleMode
from ui import draw_text, Shop, load_data, save_data

pygame.mixer.pre_init(22050, -16, 1, 512)
pygame.init()
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("🐍 Змейка 2.0")
clock = pygame.time.Clock()

MODES = [ClassicMode(), ArenaMode(), CaptureMode(), BattleMode()]
current_menu_idx = 0
in_shop = False
shop = Shop(SKINS)

particles = []
def spawn_particles(x, y, color):
    for _ in range(10):
        particles.append({"x": x, "y": y, "vx": random.uniform(-100, 100),
                          "vy": random.uniform(-100, 100), "life": random.uniform(0.3, 0.6),
                          "age": 0, "color": color})

def update_particles(dt):
    for p in particles:
        p["x"] += p["vx"] * dt
        p["y"] += p["vy"] * dt
        p["age"] += dt
    particles[:] = [p for p in particles if p["age"] < p["life"]]

def draw_particles():
    for p in particles:
        alpha = 1 - p["age"] / p["life"]
        col = (int(p["color"][0]*alpha), int(p["color"][1]*alpha), int(p["color"][2]*alpha))
        pygame.draw.circle(screen, col, (int(p["x"]), int(p["y"])), 4)

def draw_menu():
    screen.fill(BG)
    draw_text(screen, "🐍 ЗМЕЙКА 2.0", 48, W//2, 60, (100, 255, 100))
    draw_text(screen, f"🪙 {shop.coins}", 24, W - 80, 20, (255, 215, 0))

    if in_shop:
        draw_text(screen, "МАГАЗИН СКИНОВ", 36, W//2, 120, (255, 200, 100))
        for i, skin in enumerate(SKINS):
            col = (255, 255, 100) if i == shop.selected else (150, 150, 150)
            draw_text(screen, f"{skin['name']} — 50 🪙", 24, W//2, 200 + i*50, col)
        draw_text(screen, "Enter — купить/надеть", 20, W//2, 450, (200,200,200))
        draw_text(screen, "ESC — Назад", 20, W//2, 500, (200,200,200))
    else:
        draw_text(screen, "↑ ↓ — выбор режима", 20, W//2, 120)
        for i, mode in enumerate(MODES):
            col = (255, 255, 100) if i == current_menu_idx else (150, 150, 150)
            draw_text(screen, f"{mode.name}", 28, W//2, 200 + i*50, col)
        
        draw_text(screen, MODES[current_menu_idx].desc, 18, W//2, 450, (200, 200, 200))
        draw_text(screen, "ПРОБЕЛ — играть | S — магазин", 20, W//2, 500)
    
    pygame.display.flip()

def start_game(mode):
    data = load_data()
    skin = SKINS[data.get("skin", 0)]
    player = Snake(5, 5, skin["head"], skin["body"])
    
    bots = []
    if isinstance(mode, BattleMode):
        for i in range(3):
            bots.append(Bot(25, 5+i*5, (255, 50, 50), (150, 20, 20)))
    elif isinstance(mode, CaptureMode):
        bots.append(Bot(25, 20, (255, 50, 50), (150, 20, 20)))
    
    # Спавн еды
    mode.foods = [(random.randint(1, COLS-2), random.randint(1, ROWS-2)) for _ in range(5)]
    mode.player_tiles.clear()
    mode.bot_tiles.clear()
    
    running = True
    game_over = False
    score = 0
    
    while running:
        dt = clock.tick(FPS) / 1000.0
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

        if not game_over:
            if pygame.time.get_ticks() % 100 < 20:
                obstacles = set(mode.walls) if isinstance(mode, ArenaMode) else set()
                for bot in bots:
                    if bot.alive: obstacles.update(bot.body[:-1])

                player.move(COLS, ROWS, obstacles)
                if player.eat(mode.foods):
                    score += 10
                    shop.add_coins(5)
                    fx, fy = player.body[0]
                    spawn_particles(fx*CELL+CELL//2, fy*CELL+CELL//2, skin["head"])
                    mode.foods.append((random.randint(1, COLS-2), random.randint(1, ROWS-2)))

                for bot in bots:
                    if bot.alive:
                        bot.think(COLS, ROWS, mode.foods, obstacles)
                        bot.move(COLS, ROWS, obstacles)
                        bot.eat(mode.foods)

                if not player.alive: game_over = True
                if isinstance(mode, CaptureMode): mode.update(player, bots[0] if bots else None)

        update_particles(dt)
        
        screen.fill(BG)
        for x in range(0, W, CELL): pygame.draw.line(screen, (30,30,45), (x,0), (x,H))
        for y in range(0, H, CELL): pygame.draw.line(screen, (30,30,45), (0,y), (W,y))

        mode.draw(screen, CELL)
        for fx, fy in mode.foods:
            pygame.draw.circle(screen, (255,80,80), (fx*CELL+CELL//2, fy*CELL+CELL//2), CELL//2-2)

        for i, (x, y) in enumerate(player.body):
            col = player.color_head if i == 0 else player.color_body
            pygame.draw.rect(screen, col, (x*CELL+2, y*CELL+2, CELL-4, CELL-4), border_radius=6)
        
        for bot in bots:
            for i, (x, y) in enumerate(bot.body):
                col = bot.color_head if i == 0 else bot.color_body
                pygame.draw.rect(screen, col, (x*CELL+2, y*CELL+2, CELL-4, CELL-4), border_radius=6)

        draw_particles()
        draw_text(screen, f"Счёт: {score}", 20, 60, 20)
        draw_text(screen, f"🪙 {shop.coins}", 20, W - 80, 20, (255,215,0))

        if game_over:
            overlay = pygame.Surface((W, H), pygame.SRCALPHA)
            overlay.fill((0,0,0,180))
            screen.blit(overlay, (0,0))
            draw_text(screen, "GAME OVER", 48, W//2, H//2 - 30, (255,100,100))
            draw_text(screen, "R — Рестарт   ESC — Меню", 24, W//2, H//2 + 30)

        pygame.display.flip()

while True:
    clock.tick(FPS)
    draw_menu()
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            pygame.quit(); sys.exit()
        if e.type == pygame.KEYDOWN:
            if in_shop:
                if e.key == pygame.K_ESCAPE: in_shop = False
                if e.key == pygame.K_RETURN: 
                    if shop.buy(shop.selected):
                        print("Куплено!")
                if e.key == pygame.K_UP: shop.selected = (shop.selected - 1) % len(SKINS)
                if e.key == pygame.K_DOWN: shop.selected = (shop.selected + 1) % len(SKINS)
            else:
                if e.key == pygame.K_UP: current_menu_idx = (current_menu_idx - 1) % len(MODES)
                elif e.key == pygame.K_DOWN: current_menu_idx = (current_menu_idx + 1) % len(MODES)
                elif e.key == pygame.K_SPACE: start_game(MODES[current_menu_idx])
                elif e.key == pygame.K_s: in_shop = True