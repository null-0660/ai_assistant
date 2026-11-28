import pygame
import random
import sys

W, H = 600, 600
CELL = 30
COLS, ROWS = W // CELL, H // CELL
FPS = 12

BG = (25, 25, 35)
GRID = (35, 35, 50)
SNAKE_HEAD = (100, 255, 100)
SNAKE_BODY = (80, 200, 80)
FOOD = (255, 80, 80)
TEXT = (255, 255, 255)

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((W, H))
        pygame.display.set_caption("🐍 Змейка — GUI")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Arial", 24, bold=True)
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
        if self.game_over:
            return

        head_x, head_y = self.snake[0]
        dx, dy = self.direction
        new_head = (head_x + dx, head_y + dy)

        # Стены
        if not (0 <= new_head[0] < COLS and 0 <= new_head[1] < ROWS):
            self.game_over = True
            return

        # Себя
        if new_head in self.snake:
            self.game_over = True
            return

        self.snake.insert(0, new_head)

        if new_head == self.food:
            self.score += 10
            self.food = self.spawn_food()
        else:
            self.snake.pop()

    def draw(self):
        self.screen.fill(BG)

        # Сетка
        for x in range(0, W, CELL):
            pygame.draw.line(self.screen, GRID, (x, 0), (x, H))
        for y in range(0, H, CELL):
            pygame.draw.line(self.screen, GRID, (0, y), (W, y))

        # Еда
        fx, fy = self.food
        pygame.draw.circle(self.screen, FOOD,
                           (fx * CELL + CELL // 2, fy * CELL + CELL // 2),
                           CELL // 2 - 4)

        # Змейка
        for i, (x, y) in enumerate(self.snake):
            col = SNAKE_HEAD if i == 0 else SNAKE_BODY
            rect = pygame.Rect(x * CELL + 2, y * CELL + 2, CELL - 4, CELL - 4)
            pygame.draw.rect(self.screen, col, rect, border_radius=6)

        # Счёт
        score_surf = self.font.render(f"Счёт: {self.score}", True, TEXT)
        self.screen.blit(score_surf, (10, 10))

        if self.game_over:
            over_surf = self.font.render("GAME OVER — R для рестарта", True, (255, 100, 100))
            self.screen.blit(over_surf, (W // 2 - over_surf.get_width() // 2, H // 2))

        pygame.display.flip()

    def run(self):
        while True:
            self.clock.tick(FPS)
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    pygame.quit()
                    return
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