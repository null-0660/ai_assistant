import pygame
import random
import math
import array
import os

W, H = 600, 600
CELL = 30
COLS, ROWS = W // CELL, H // CELL
BASE_FPS = 8

BG_TOP = (20, 20, 30)
BG_BOT = (40, 30, 60)
GRID = (40, 40, 60)
SNAKE_HEAD = (100, 255, 120)
SNAKE_BODY = (70, 200, 90)
SNAKE_SHADOW = (20, 80, 30)
FOOD = (255, 80, 80)
FOOD_GLOW = (255, 150, 150)
TEXT = (230, 230, 255)
GOLD = (255, 215, 0)

HIGHSCORE_FILE = os.path.join(os.path.dirname(__file__), "highscore.txt")


def make_sound(freq, dur, volume=0.1):
    rate = 22050
    n = int(rate * dur)
    buf = array.array('h')
    for i in range(n):
        t = i / rate
        v = math.sin(2 * math.pi * freq * t) * math.exp(-5 * t)
        buf.append(int(v * 32767 * volume))
    return pygame.mixer.Sound(buffer=buf.tobytes())


def load_highscore():
    if os.path.exists(HIGHSCORE_FILE):
        try:
            with open(HIGHSCORE_FILE, "r") as f:
                return int(f.read().strip())
        except:
            return 0
    return 0


def save_highscore(score):
    try:
        with open(HIGHSCORE_FILE, "w") as f:
            f.write(str(score))
    except:
        pass


class Particle:
    def __init__(self, x, y, color):
        self.x = x; self.y = y
        angle = random.uniform(0, 6.28)
        speed = random.uniform(50, 200)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.life = random.uniform(0.3, 0.8)
        self.age = 0
        self.color = color
        self.size = random.randint(2, 5)

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vy += 200 * dt
        self.age += dt

    def draw(self, screen):
        if self.age < self.life:
            alpha = 1 - self.age / self.life
            col = (int(self.color[0] * alpha), int(self.color[1] * alpha), int(self.color[2] * alpha))
            pygame.draw.circle(screen, col, (int(self.x), int(self.y)), self.size)

    def done(self):
        return self.age >= self.life


class Game:
    def __init__(self):
        pygame.mixer.pre_init(22050, -16, 1, 512)
        pygame.init()
        self.screen = pygame.display.set_mode((W, H))
        pygame.display.set_caption("🐍 Змейка — Финальная версия")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Arial", 24, bold=True)
        self.big_font = pygame.font.SysFont("Arial", 48, bold=True)
        self.huge_font = pygame.font.SysFont("Arial", 64, bold=True)
        self.time = 0
        self.particles = []
        self.shake = 0
        self.highscore = load_highscore()
        self.sound_eat = make_sound(800, 0.1)
        self.sound_die = make_sound(200, 0.3, 0.15)
        self.sound_start = make_sound(600, 0.15)
        self.reset()

    def reset(self):
        self.snake = [(10, 10), (9, 10), (8, 10)]
        self.direction = (1, 0)
        self.food = self.spawn_food()
        self.score = 0
        self.game_over = False
        self.menu = True
        self.particles = []
        self.shake = 0
        self.move_counter = 0
        self.speed = BASE_FPS

    def spawn_food(self):
        while True:
            pos = (random.randint(0, COLS-1), random.randint(0, ROWS-1))
            if pos not in self.snake:
                return pos

    def spawn_particles(self, x, y, color, count=20):
        for _ in range(count):
            self.particles.append(Particle(x, y, color))

    def update(self, dt):
        if self.menu or self.game_over: return

        # Ускорение с каждым очком
        self.speed = BASE_FPS + min(self.score // 30, 12)

        self.move_counter += self.speed * dt
        if self.move_counter < 1: 
            for p in self.particles: p.update(dt)
            self.particles = [p for p in self.particles if not p.done()]
            return
        self.move_counter = 0

        head_x, head_y = self.snake[0]
        dx, dy = self.direction
        new_head = (head_x + dx, head_y + dy)

        if not (0 <= new_head[0] < COLS and 0 <= new_head[1] < ROWS):
            self.die(); return
        if new_head in self.snake:
            self.die(); return

        self.snake.insert(0, new_head)

        if new_head == self.food:
            self.score += 10
            fx = self.food[0] * CELL + CELL // 2
            fy = self.food[1] * CELL + CELL // 2
            self.spawn_particles(fx, fy, FOOD, 20)
            self.sound_eat.play()
            self.food = self.spawn_food()
        else:
            self.snake.pop()

        for p in self.particles: p.update(dt)
        self.particles = [p for p in self.particles if not p.done()]
        if self.shake > 0: self.shake -= 1

    def die(self):
        self.game_over = True
        self.shake = 15
        self.sound_die.play()
        for x, y in self.snake:
            self.spawn_particles(x * CELL + CELL // 2, y * CELL + CELL // 2, SNAKE_HEAD, 8)
        if self.score > self.highscore:
            self.highscore = self.score
            save_highscore(self.highscore)

    def draw(self):
        offset_x = random.randint(-self.shake, self.shake) if self.shake > 0 else 0
        offset_y = random.randint(-self.shake, self.shake) if self.shake > 0 else 0

        for y in range(H):
            t = y / H
            col = (int(BG_TOP[0]*(1-t) + BG_BOT[0]*t),
                   int(BG_TOP[1]*(1-t) + BG_BOT[1]*t),
                   int(BG_TOP[2]*(1-t) + BG_BOT[2]*t))
            pygame.draw.line(self.screen, col, (0, y), (W, y))

        for x in range(0, W, CELL):
            pygame.draw.line(self.screen, GRID, (x, 0), (x, H))
        for y in range(0, H, CELL):
            pygame.draw.line(self.screen, GRID, (0, y), (W, y))

        # Еда
        if not self.game_over:
            fx, fy = self.food
            cx = fx * CELL + CELL // 2 + offset_x
            cy = fy * CELL + CELL // 2 + offset_y
            pulse = 1 + 0.2 * math.sin(self.time * 5)
            r = int((CELL // 2 - 4) * pulse)
            glow = pygame.Surface((r*4, r*4), pygame.SRCALPHA)
            pygame.draw.circle(glow, (*FOOD_GLOW, 60), (r*2, r*2), r*2)
            self.screen.blit(glow, (cx - r*2, cy - r*2))
            pygame.draw.circle(self.screen, FOOD, (cx, cy), r)

        # Змейка
        for i, (x, y) in enumerate(self.snake):
            px, py = x * CELL + offset_x, y * CELL + offset_y
            if i == 0:
                col = SNAKE_HEAD
            else:
                t = i / max(1, len(self.snake) - 1)
                col = (int(SNAKE_HEAD[0]*(1-t) + SNAKE_BODY[0]*t),
                       int(SNAKE_HEAD[1]*(1-t) + SNAKE_BODY[1]*t),
                       int(SNAKE_HEAD[2]*(1-t) + SNAKE_BODY[2]*t))
            pygame.draw.rect(self.screen, SNAKE_SHADOW, (px+4, py+4, CELL-4, CELL-4), border_radius=8)
            pygame.draw.rect(self.screen, col, (px+2, py+2, CELL-4, CELL-4), border_radius=8)
            if i == 0:
                eye_ox = self.direction[0] * 6
                eye_oy = self.direction[1] * 6
                if self.direction in [(1, 0), (-1, 0)]:
                    pygame.draw.circle(self.screen, (0,0,0), (px+CELL//2+eye_ox, py+10), 3)
                    pygame.draw.circle(self.screen, (0,0,0), (px+CELL//2+eye_ox, py+CELL-10), 3)
                else:
                    pygame.draw.circle(self.screen, (0,0,0), (px+10, py+CELL//2+eye_oy), 3)
                    pygame.draw.circle(self.screen, (0,0,0), (px+CELL-10, py+CELL//2+eye_oy), 3)

        for p in self.particles: p.draw(self.screen)

        # HUD
        score_surf = self.font.render(f"Счёт: {self.score}", True, TEXT)
        self.screen.blit(score_surf, (10, 10))
        high_surf = self.font.render(f"Рекорд: {self.highscore}", True, GOLD)
        self.screen.blit(high_surf, (10, 40))

        # Меню
        if self.menu:
            overlay = pygame.Surface((W, H), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            self.screen.blit(overlay, (0, 0))
            
            title = self.huge_font.render("🐍 ЗМЕЙКА", True, SNAKE_HEAD)
            self.screen.blit(title, (W//2 - title.get_width()//2, H//2 - 120))
            
            hint = self.font.render("Нажми ПРОБЕЛ чтобы начать", True, TEXT)
            self.screen.blit(hint, (W//2 - hint.get_width()//2, H//2 + 30))
            
            rules = self.font.render("↑ ↓ ← → — управление", True, (180, 180, 200))
            self.screen.blit(rules, (W//2 - rules.get_width()//2, H//2 + 80))
            
            hi_text = self.font.render(f"Твой рекорд: {self.highscore}", True, GOLD)
            self.screen.blit(hi_text, (W//2 - hi_text.get_width()//2, H//2 + 130))

        if self.game_over:
            over_surf = self.big_font.render("GAME OVER", True, (255, 100, 100))
            self.screen.blit(over_surf, (W//2 - over_surf.get_width()//2, H//2 - 40))
            hint_surf = self.font.render("R — заново", True, TEXT)
            self.screen.blit(hint_surf, (W//2 - hint_surf.get_width()//2, H//2 + 30))

        pygame.display.flip()

    def run(self):
        while True:
            dt = self.clock.tick(60) / 1000.0
            self.time += dt
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    pygame.quit(); return
                if e.type == pygame.KEYDOWN:
                    if e.key == pygame.K_r:
                        self.reset()
                    if e.key == pygame.K_SPACE and self.menu:
                        self.menu = False
                        self.sound_start.play()
                    if not self.menu and not self.game_over:
                        if e.key == pygame.K_UP and self.direction != (0, 1):
                            self.direction = (0, -1)
                        elif e.key == pygame.K_DOWN and self.direction != (0, -1):
                            self.direction = (0, 1)
                        elif e.key == pygame.K_LEFT and self.direction != (1, 0):
                            self.direction = (-1, 0)
                        elif e.key == pygame.K_RIGHT and self.direction != (-1, 0):
                            self.direction = (1, 0)

            self.update(dt)
            self.draw()


if __name__ == "__main__":
    Game().run()