import random
import pygame
import sys
from food import Food

pygame.init()

WIDTH = 900
HEIGHT = 700
FPS = 40
HEAD_SIZE = 50

BLACK = (0, 0, 0)
RED = (255, 0, 0)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()

class Snake():
    
    def __init__(self, screen_width, screen_height, head_size):
        x = random.randint(0, screen_width - head_size)
        y = random.randint(0, screen_height - head_size)
        self.head = pygame.Rect(x, y, head_size, head_size)
        self.body: list[pygame.Rect] = []
        self.body = []
        self.body_size = int(head_size * 0.8)
        self.dx = 0
        self.dy = 0
        self.speed = 5
        self.color = (100, 200, 100)
        self.pulse_start = None
        self.pulse_width = 10
        self.pulse_speed = 20
        self.pulse_amp = 0.5
        self.segments_per_food = 10
        self.pending = 0
        
    def draw_head(self, screen):
        extra = round(self.head.width * (self.pulse_scale(0) - 1))
        pygame.draw.rect(screen, self.color, self.head.inflate(extra, extra))

    def draw_body(self, screen: pygame.Surface):
        for i, piece in enumerate(self.body, start=1):
            extra = round(piece.width * (self.pulse_scale(i) - 1))
            pygame.draw.rect(screen, self.color, piece.inflate(extra, extra))
        
    def move_head(self):
        self.head.x += self.dx * self.speed
        self.head.y += self.dy * self.speed

    def move_body(self):
        tail = self.body[-1].center if self.body else self.head.center

        for i in range(len(self.body) - 1, 0, -1):
            self.body[i].center = self.body[i - 1].center
            
        if self.body:
            self.body[0].center = self.head.center

        if self.pending > 0:
            new = pygame.Rect(0, 0, self.body_size, self.body_size)
            new.center = tail
            self.body.append(new)
            self.pending -= 1

    def change_direction(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_w]:
            if self.dy != 1:
                self.dx = 0
                self.dy = -1
        elif keys[pygame.K_a]:
            if self.dx != 1:
                self.dx = -1
                self.dy = 0
        elif keys[pygame.K_s]:
            if self.dy != -1:
                self.dx = 0
                self.dy = 1
        elif keys[pygame.K_d]:
            if self.dx != -1:
                self.dx = 1
                self.dy = 0

    def grow(self):
        new = pygame.Rect(0, 0, self.body_size, self.body_size)
        new.center = self.head.center
        self.body.append(new)
        self.pending += self.segments_per_food
        self.pulse_start = pygame.time.get_ticks()

    def draw(self, screen: pygame.Surface):
        self.draw_body(screen)
        self.draw_head(screen)

    def move(self):
        self.move_body()
        self.move_head()

    def wrap(self, width, height):
        if self.head.right > width:
            self.head.left = 0
        elif self.head.left < 0:
            self.head.right = width

        if self.head.bottom > height:
            self.head.top = 0
        elif self.head.top < 0:
            self.head.bottom = height

    def pulse_scale(self, index):
        if self.pulse_start is None:
            return 1
        elapsed = (pygame.time.get_ticks() - self.pulse_start) / 1000
        center = elapsed * self.pulse_speed
        if center - self.pulse_width > len(self.body):
            self.pulse_start = None
            return 1
        bump = max(0, 1 - abs(index - center) / self.pulse_width)
        return 1 + self.pulse_amp * bump

def game_over(hero):
    skip = 2 * hero.head.width // hero.speed
    if hero.head.collidelist(hero.body[skip:]) != -1:
        print('game over')
        pygame.quit()
        sys.exit()

background = pygame.Surface((WIDTH, HEIGHT))
background.fill((30, 30, 30))

for y in range(0, HEIGHT, 50):
    pygame.draw.line(background, (60, 60, 60), (0, y), (WIDTH, y))
            
snake = Snake(WIDTH, HEIGHT, HEAD_SIZE)
food = Food(30, WIDTH, HEIGHT, HEAD_SIZE)

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            exit()
            
    screen.blit(background, (0, 0))
    food.draw(screen)

    if snake.head.colliderect(food.rect):
        snake.grow()
        food.respawn([snake.head, *snake.body])

    snake.draw(screen)
    snake.move()
    snake.wrap(WIDTH, HEIGHT)
    game_over(snake)
    snake.change_direction()
    
    pygame.display.update()
    clock.tick(FPS)