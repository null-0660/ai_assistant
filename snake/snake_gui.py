import pygame
import random
import math

W, H = 600, 600
CELL = 30
COLS, ROWS = W // CELL, H // CELL
FPS = 12

BG_TOP = (20, 20, 30)
BG_BOT = (40, 30, 60)
GRID = (40, 40, 60)
SNAKE_HEAD = (100, 255, 120)
SNAKE_BODY = (70, 200, 90)
SNAKE_SHADOW = (20, 80, 30)
FOOD = (255, 80, 80)
FOOD_GLOW = (255, 150, 150)
TEXT = (230, 230, 255)


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((W, H))
        pygame.display.set_caption("🐍 Змейка — Красивая версия")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Arial", 24, bold=True)
        self.big_font = pygame.font.SysFont("Arial", 48, bold=True)
        self.time = 0
        self.reset()

    def reset(self):
        self.snake = [(10, 10), (9, 10), (8, 10)]
        self.direction = (1, 0)
        self.food = self.spawn_food()
        self.score = 0
        self.game_over = False

    def spawn_food(self):
        while True:
            pos = (random.randint(0, COLS-1), random.randint(0, ROWS-1))
            if pos not in self.snake:
                return pos

    def update(self):
        if self.game_over: return

        head_x, head_y = self.snake[0]
        dx, dy = self.direction
        new_head = (head_x + dx, head_y + dy)

        if not (0 <= new_head[0] < COLS and 0 <= new_head[1] < ROWS):
            self.game_over = True; return
        if new_head in self.snake:
            self.game_over = True; return

        self.snake.insert(0, new_head)

        if new_head == self.food:
            self.score += 10
            self.food = self.spawn_food()
        else:
            self.snake.pop()

    def draw(self):
        # Градиентный фон
        for y in range(H):
            t = y / H
            col = (
                int(BG_TOP[0] * (1-t) + BG_BOT[0] * t),
                int(BG_TOP[1] * (1-t) + BG_BOT[1] * t),
                int(BG_TOP[2] * (1-t) + BG_BOT[2] * t),
            )
            pygame.draw.line(self.screen, col, (0, y), (W, y))

        # Сетка
        for x in range(0, W, CELL):
            pygame.draw.line(self.screen, GRID, (x, 0), (x, H))
        for y in range(0, H, CELL):
            pygame.draw.line(self.screen, GRID, (0, y), (W, y))

        # Еда с пульсацией
        fx, fy = self.food
        cx = fx * CELL + CELL // 2
        cy = fy * CELL + CELL // 2
        pulse = 1 + 0.2 * math.sin(self.time * 5)
        r = int((CELL // 2 - 4) * pulse)

        # Свечение еды
        glow = pygame.Surface((r*4, r*4), pygame.SRCALPHA)
        pygame.draw.circle(glow, (*FOOD_GLOW, 60), (r*2, r*2), r*2)
        self.screen.blit(glow, (cx - r*2, cy - r*2))

        pygame.draw.circle(self.screen, FOOD, (cx, cy), r)
        pygame.draw.circle(self.screen, (255, 200, 200), (cx - 4, cy - 4), 4)

        # Змейка
        for i, (x, y) in enumerate(self.snake):
            px, py = x * CELL, y * CELL
            if i == 0:
                col = SNAKE_HEAD
            else:
                # Плавный переход цвета от головы к хвосту
                t = i / max(1, len(self.snake) - 1)
                col = (
                    int(SNAKE_HEAD[0] * (1-t) + SNAKE_BODY[0] * t),
                    int(SNAKE_HEAD[1] * (1-t) + SNAKE_BODY[1] * t),
                    int(SNAKE_HEAD[2] * (1-t) + SNAKE_BODY[2] * t),
                )

            # Тень
            pygame.draw.rect(self.screen, SNAKE_SHADOW, (px + 4, py + 4, CELL - 4, CELL - 4), border_radius=8)

            # Тело
            pygame.draw.rect(self.screen, col, (px + 2, py + 2, CELL - 4, CELL - 4), border_radius=8)

            # Блик
            pygame.draw.rect(self.screen, (255, 255, 255, 50), (px + 4, py + 4, CELL - 12, 6), border_radius=3)

            # Глаза на голове
            if i == 0:
                eye_offset_x = self.direction[0] * 6
                eye_offset_y = self.direction[1] * 6
                if self.direction == (1, 0) or self.direction == (-1, 0):
                    pygame.draw.circle(self.screen, (0, 0, 0), (px + CELL//2 + eye_offset_x, py + 10), 3)
                    pygame.draw.circle(self.screen, (0, 0, 0), (px + CELL//2 + eye_offset_x, py + CELL - 10), 3)
                else:
                    pygame.draw.circle(self.screen, (0, 0, 0), (px + 10, py + CELL//2 + eye_offset_y), 3)
                    pygame.draw.circle(self.screen, (0, 0, 0), (px + CELL - 10, py + CELL//2 + eye_offset_y), 3)

        # Счёт
        score_surf = self.font.render(f"Счёт: {self.score}", True, TEXT)
        self.screen.blit(score_surf, (10, 10))

        if self.game_over:
            over_surf = self.big_font.render("GAME OVER", True, (255, 100, 100))
            self.screen.blit(over_surf, (W // 2 - over_surf.get_width() // 2, H // 2 - 30))
            hint_surf = self.font.render("R — начать заново", True, TEXT)
            self.screen.blit(hint_surf, (W // 2 - hint_surf.get_width() // 2, H // 2 + 30))

        pygame.display.flip()

    def run(self):
        while True:
            self.clock.tick(FPS)
            self.time += 1 / FPS
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    pygame.quit(); return
                if e.type == pygame.KEYDOWN:
                    if e.key == pygame.K_r:
                        self.reset()
                    if not self.game_over:
                        if e.key == pygame.K_UP and self.direction != (0, 1):
                            self.direction = (0, -1)
                        elif e.key == pygame.K_DOWN and self.direction != (0, -1):
                            self.direction = (0, 1)
                        elif e.key == pygame.K_LEFT and self.direction != (1, 0):
                            self.direction = (-1, 0)
                        elif e.key == pygame.K_RIGHT and self.direction != (-1, 0):
                            self.direction = (1, 0)

            self.update()
            self.draw()


if __name__ == "__main__":
    Game().run()