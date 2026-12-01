import pygame
import sys
import random
from settings import W, H, CELL, COLS, ROWS, FPS, BG, SKINS
from entities import Snake, Bot
from modes import ClassicMode, ArenaMode, CaptureMode, BattleMode
from ui import draw_text, Shop

# Инициализация
pygame.init()
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Змейка 2.0")
clock = pygame.time.Clock()

# Меню и магазин
MODES = [ClassicMode(), ArenaMode(), CaptureMode(), BattleMode()]
menu_idx = 0
state = "MENU" # MENU, SHOP, PLAY, GAMEOVER
shop = Shop()

# Игровые объекты
player = None
bots = []
current_mode = None
score = 0
move_timer = 0
MOVE_DELAY = 0.12 # Скорость змейки (секунд на шаг)

def reset_game(mode):
    global player, bots, score, move_timer
    mode.reset()
    current_mode = mode
    
    skin = SKINS[shop.current_skin]
    player = Snake(5, 5, skin["head"], skin["body"])
    
    bots = []
    if isinstance(mode, BattleMode):
        for i in range(3):
            bots.append(Bot(COLS-5, 5 + i*5, (255, 50, 50), (150, 20, 20)))
    elif isinstance(mode, CaptureMode):
        bots.append(Bot(COLS-5, ROWS-5, (255, 50, 50), (150, 20, 20)))
        
    score = 0
    move_timer = 0
    return mode

def draw_grid():
    for x in range(0, W, CELL):
        pygame.draw.line(screen, (35, 35, 50), (x, 0), (x, H))
    for y in range(0, H, CELL):
        pygame.draw.line(screen, (35, 35, 50), (0, y), (W, y))

def draw_snake(s):
    for i, (x, y) in enumerate(s.body):
        col = s.color_head if i == 0 else s.color_body
        rect = pygame.Rect(x*CELL+2, y*CELL+2, CELL-4, CELL-4)
        pygame.draw.rect(screen, col, rect, border_radius=6)
        
        # Глаза для головы
        if i == 0:
            if s.direction in ["LEFT", "RIGHT"]:
                pygame.draw.circle(screen, (0,0,0), (rect.centerx, rect.top+6), 3)
                pygame.draw.circle(screen, (0,0,0), (rect.centerx, rect.bottom-6), 3)
            else:
                pygame.draw.circle(screen, (0,0,0), (rect.left+6, rect.centery), 3)
                pygame.draw.circle(screen, (0,0,0), (rect.right-6, rect.centery), 3)

while True:
    dt = clock.tick(FPS) / 1000.0
    
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
            
        if e.type == pygame.KEYDOWN:
            if state == "MENU":
                if e.key == pygame.K_UP: menu_idx = (menu_idx - 1) % len(MODES)
                elif e.key == pygame.K_DOWN: menu_idx = (menu_idx + 1) % len(MODES)
                elif e.key == pygame.K_s: state = "SHOP"
                elif e.key == pygame.K_SPACE:
                    current_mode = reset_game(MODES[menu_idx])
                    state = "PLAY"
                    
            elif state == "SHOP":
                if e.key == pygame.K_UP: shop.selected = (shop.selected - 1) % len(SKINS)
                elif e.key == pygame.K_DOWN: shop.selected = (shop.selected + 1) % len(SKINS)
                elif e.key == pygame.K_RETURN: shop.buy_or_equip()
                elif e.key == pygame.K_ESCAPE: state = "MENU"
                
            elif state == "PLAY":
                if e.key == pygame.K_ESCAPE: state = "MENU"
                elif player and player.alive:
                    if e.key == pygame.K_UP: player.change_dir("UP")
                    elif e.key == pygame.K_DOWN: player.change_dir("DOWN")
                    elif e.key == pygame.K_LEFT: player.change_dir("LEFT")
                    elif e.key == pygame.K_RIGHT: player.change_dir("RIGHT")
                    
            elif state == "GAMEOVER":
                if e.key == pygame.K_ESCAPE: state = "MENU"
                elif e.key == pygame.K_r: 
                    current_mode = reset_game(current_mode)
                    state = "PLAY"

    # --- ЛОГИКА ИГРЫ ---
    if state == "PLAY":
        move_timer += dt
        if move_timer >= MOVE_DELAY:
            move_timer = 0
            
            # Препятствия (стены + боты)
            obstacles = set(current_mode.walls)
            for bot in bots:
                if bot.alive: obstacles.update(bot.body)
                
            # Движение игрока
            player.move(COLS, ROWS, obstacles)
            if player.eat(current_mode.foods):
                score += 10
                shop.add_coins(5)
                current_mode.foods.append((random.randint(1, COLS-2), random.randint(1, ROWS-2)))
                
            # Движение ботов
            for bot in bots:
                if bot.alive:
                    bot.think(COLS, ROWS, current_mode.foods, obstacles)
                    bot.move(COLS, ROWS, obstacles)
                    bot.eat(current_mode.foods)
            
            # Обновление режима
            current_mode.update(player, bots)
            
            # Проверка смерти
            if not player.alive:
                state = "GAMEOVER"

    # --- ОТРИСОВКА ---
    screen.fill(BG)
    
    if state == "MENU":
        draw_text(screen, "SNAKE 2.0", 48, W//2, 60, (100, 255, 100))
        draw_text(screen, f"Coins: {shop.coins}", 24, 100, 30, (255, 215, 0))
        
        for i, mode in enumerate(MODES):
            col = (255, 255, 100) if i == menu_idx else (150, 150, 150)
            draw_text(screen, mode.name, 32, W//2, 180 + i*60, col)
            
        draw_text(screen, MODES[menu_idx].desc, 20, W//2, 450, (200, 200, 200))
        draw_text(screen, "SPACE - Играть | S - Магазин", 20, W//2, 520, (100, 200, 255))
        
    elif state == "SHOP":
        draw_text(screen, "МАГАЗИН СКИНОВ", 36, W//2, 60, (255, 200, 100))
        draw_text(screen, f"Coins: {shop.coins}", 24, 100, 30, (255, 215, 0))
        
        unlocked = shop.data.get("unlocked", [0])
        equipped = shop.current_skin
        
        for i, skin in enumerate(SKINS):
            col = (255, 255, 100) if i == shop.selected else (150, 150, 150)
            status = "(Надет)" if i == equipped else ("(Куплен)" if i in unlocked else "50 Coins")
            draw_text(screen, f"{skin['name']} {status}", 24, W//2, 180 + i*50, col)
            
        draw_text(screen, "ENTER - Выбрать/Купить", 20, W//2, 450, (200, 200, 200))
        draw_text(screen, "ESC - Назад", 20, W//2, 500, (200, 200, 200))
        
    elif state in ["PLAY", "GAMEOVER"]:
        draw_grid()
        
        # Отрисовка режима (стены, захват)
        current_mode.draw(screen, CELL)
        
        # Еда
        for fx, fy in current_mode.foods:
            pygame.draw.circle(screen, (255, 80, 80), (fx*CELL+CELL//2, fy*CELL+CELL//2), CELL//2-4)
            
        # Змейки
        for bot in bots:
            if bot.alive: draw_snake(bot)
        if player.alive: draw_snake(player)
        
        # Интерфейс
        draw_text(screen, f"Счёт: {score}", 24, 80, 20)
        draw_text(screen, f"Монеты: {shop.coins}", 24, W-100, 20, (255, 215, 0))
        
        if state == "GAMEOVER":
            overlay = pygame.Surface((W, H), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            screen.blit(overlay, (0, 0))
            draw_text(screen, "GAME OVER", 64, W//2, H//2 - 40, (255, 100, 100))
            draw_text(screen, "R - Рестарт | ESC - Меню", 24, W//2, H//2 + 40)

    pygame.display.flip()