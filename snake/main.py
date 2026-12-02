import pygame
import sys
from settings import W, H, FPS, SKINS
from modes import MODES
from ui import Shop, draw_menu, draw_shop
from fx import draw_text

pygame.init()
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("🐍 Змейка 2.0")
clock = pygame.time.Clock()

shop = Shop()
state = "MENU"
menu_idx = 0
shop_idx = 0
world = None
time = 0

while True:
    dt = clock.tick(FPS) / 1000.0
    time += dt
    
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            pygame.quit(); sys.exit()
            
        if e.type == pygame.KEYDOWN:
            if state == "MENU":
                if e.key == pygame.K_UP: menu_idx = (menu_idx - 1) % len(MODES)
                elif e.key == pygame.K_DOWN: menu_idx = (menu_idx + 1) % len(MODES)
                elif e.key == pygame.K_s: state = "SHOP"
                elif e.key == pygame.K_SPACE:
                    world = MODES[menu_idx](SKINS[shop.equipped])
                    state = "PLAY"
                    
            elif state == "SHOP":
                if e.key == pygame.K_UP: shop_idx = (shop_idx - 1) % len(SKINS)
                elif e.key == pygame.K_DOWN: shop_idx = (shop_idx + 1) % len(SKINS)
                elif e.key == pygame.K_RETURN: shop.buy_or_equip(shop_idx)
                elif e.key == pygame.K_ESCAPE: state = "MENU"
                
            elif state == "PLAY":
                if e.key == pygame.K_ESCAPE: state = "MENU"
                elif world and world.player.alive:
                    if e.key == pygame.K_UP: world.player.change_dir("UP")
                    elif e.key == pygame.K_DOWN: world.player.change_dir("DOWN")
                    elif e.key == pygame.K_LEFT: world.player.change_dir("LEFT")
                    elif e.key == pygame.K_RIGHT: world.player.change_dir("RIGHT")

    if state == "MENU":
        draw_menu(screen, shop, menu_idx, time)
    elif state == "SHOP":
        draw_shop(screen, shop, shop_idx, time)
    elif state == "PLAY":
        if not world.over and world.player.alive:
            world.update(dt)
        
        world.draw(screen)
        
        if not world.player.alive:
            overlay = pygame.Surface((W, H), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            screen.blit(overlay, (0, 0))
            draw_text(screen, "GAME OVER", 80, (W//2, H//2 - 40), (255, 50, 50), "center", shadow=True)
            draw_text(screen, "ESC — Меню", 32, (W//2, H//2 + 60), (200,200,200), "center", shadow=True)

    pygame.display.flip()