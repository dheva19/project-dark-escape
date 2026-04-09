import pygame
import random
import math
from settings import *

class Entity(pygame.sprite.Sprite):
    def __init__(self, x, y, color, size):
        super().__init__()
        self.image = pygame.Surface((size, size))
        self.image.fill(color)
        self.rect = self.image.get_rect(center=(x, y))
        self.pos = pygame.math.Vector2(x, y)

class Player(Entity):
    def __init__(self):
        super().__init__(WIDTH//2, HEIGHT//2, (0, 150, 0), 20)
        self.speed = PLAYER_SPEED
        self.flashlight_on = True
        self.battery = 100.0
        self.battery_drain = BATTERY_DRAIN_DEFAULT
        self.keys_held = 0
        self.angle = 0

    def update(self):
        keys = pygame.key.get_pressed()
        move = pygame.math.Vector2(0, 0)
        if keys[pygame.K_w]: move.y = -1
        if keys[pygame.K_s]: move.y = 1
        if keys[pygame.K_a]: move.x = -1
        if keys[pygame.K_d]: move.x = 1
        
        if move.length() > 0:
            self.pos += move.normalize() * self.speed
        
        self.pos.x = max(10, min(WIDTH - 10, self.pos.x))
        self.pos.y = max(10, min(HEIGHT - 10, self.pos.y))
        self.rect.center = self.pos

        mx, my = pygame.mouse.get_pos()
        self.angle = math.atan2(my - self.pos.y, mx - self.pos.x)

        if self.flashlight_on and self.battery > 0:
            self.battery -= self.battery_drain
        if self.battery <= 0:
            self.flashlight_on = False

class Monster(Entity):
    def __init__(self, target, speed):
        spawn_pos = random.choice([
            (random.randint(0, WIDTH), -50), 
            (random.randint(0, WIDTH), HEIGHT + 50), 
            (-50, random.randint(0, HEIGHT))
        ])
        super().__init__(spawn_pos[0], spawn_pos[1], RED, 25)
        self.target = target
        self.speed = speed

    def update(self):
        direction = self.target.pos - self.pos
        if direction.length() > 0:
            self.pos += direction.normalize() * self.speed
        self.rect.center = self.pos

class Key(Entity):
    def __init__(self):
        super().__init__(random.randint(50, WIDTH-50), random.randint(50, HEIGHT-50), YELLOW, 12)

class Door(Entity):
    def __init__(self):
        super().__init__(random.randint(50, WIDTH-50), random.randint(50, HEIGHT-50), GREEN, 40)