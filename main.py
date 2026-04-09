import pygame
import random
import math
from settings import *
from entities import Player, Monster, Key, Door
from utils import load_assets

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Dark Escape")
        self.clock = pygame.time.Clock()
        self.assets = load_assets()
        
        self.font_s = pygame.font.SysFont("Courier New", 18, bold=True)
        self.font_m = pygame.font.SysFont("Courier New", 32, bold=True)
        self.font_l = pygame.font.SysFont("Courier New", 64, bold=True)

        self.state = "MENU"
        self.stage_level = 0
        self.score = 0
        self.fog = pygame.Surface((WIDTH, HEIGHT))
        
        if not pygame.mixer.music.get_busy():
            try: pygame.mixer.music.play(-1)
            except: pass

    def reset_stage(self):
        self.stage_level += 1
        self.num_keys = random.randint(1, 4)
        self.num_monsters = random.randint(1, 1 + (self.stage_level // 2))
        self.monster_speed = round(random.uniform(1.6, 2.3 + (self.stage_level * 0.1)), 1)
        
        self.player = Player()
        self.player.battery_drain = round(random.uniform(0.06, 0.18), 3)
        
        self.all_sprites = pygame.sprite.Group(self.player)
        self.keys_group = pygame.sprite.Group()
        self.monster_group = pygame.sprite.Group()
        self.door_group = pygame.sprite.Group()

        for _ in range(self.num_keys):
            k = Key(); self.keys_group.add(k); self.all_sprites.add(k)
        for _ in range(self.num_monsters):
            m = Monster(self.player, self.monster_speed); self.monster_group.add(m); self.all_sprites.add(m)
        
        self.door = None
        self.ping_timer = 0
        self.intro_timer = 180 
        self.state = "STAGE_INTRO"

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if self.state == "MENU":
                if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    self.stage_level = 0; self.score = 0; self.reset_stage()
            elif self.state == "PLAYING":
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if self.player.battery > 0:
                        self.player.flashlight_on = not self.player.flashlight_on
            elif self.state == "GAME_OVER":
                if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                    self.state = "MENU"
        return True

    def update(self):
        if self.state == "PLAYING":
            self.all_sprites.update()

            if pygame.sprite.spritecollide(self.player, self.keys_group, True):
                self.player.keys_held += 1
                if self.player.keys_held >= self.num_keys and not self.door:
                    self.door = Door(); self.door_group.add(self.door); self.all_sprites.add(self.door)
                    self.ping_timer = 80 
            
            if self.door and self.player.rect.colliderect(self.door.rect):
                self.score += 1; self.reset_stage()
            
            if pygame.sprite.spritecollide(self.player, self.monster_group, False):
                self.state = "GAME_OVER"
                if self.assets["jumpscare_sound"]: self.assets["jumpscare_sound"].play()
            
            if self.ping_timer > 0: self.ping_timer -= 1

    def draw(self):
        if self.state == "MENU":
            self.screen.fill(BLACK)
            title = self.font_l.render("DARK ESCAPE", True, RED)
            instr = self.font_m.render("Press SPACE to Start", True, WHITE)
            self.screen.blit(title, (WIDTH//2 - title.get_width()//2, 200))
            self.screen.blit(instr, (WIDTH//2 - instr.get_width()//2, 350))

        elif self.state == "STAGE_INTRO":
            self.screen.fill(BLACK)
            title = self.font_m.render(f"--- STAGE {self.stage_level} ---", True, RED)
            obj = self.font_s.render(f"Objective : Collect {self.num_keys} Keys", True, WHITE)
            self.screen.blit(title, (WIDTH//2 - title.get_width()//2, 180))
            self.screen.blit(obj, (WIDTH//2 - obj.get_width()//2, 260))
            self.intro_timer -= 1
            if self.intro_timer <= 0: self.state = "PLAYING"

        elif self.state == "PLAYING":
            self.screen.fill(DARK_GRAY)
            self.all_sprites.draw(self.screen)
            
            self.fog.fill(BLACK)
            fog_alpha = 255 if self.ping_timer == 0 or self.ping_timer % 20 > 10 else 180
            self.fog.set_alpha(fog_alpha)
            
            pygame.draw.circle(self.fog, WHITE, (int(self.player.pos.x), int(self.player.pos.y)), 40)
            if self.player.flashlight_on:
                p1 = self.player.pos
                p2 = p1 + pygame.math.Vector2(math.cos(self.player.angle-0.5), math.sin(self.player.angle-0.5)) * 300
                p3 = p1 + pygame.math.Vector2(math.cos(self.player.angle+0.5), math.sin(self.player.angle+0.5)) * 300
                pygame.draw.polygon(self.fog, WHITE, [p1, p2, p3])
            
            self.fog.set_colorkey(WHITE)
            self.screen.blit(self.fog, (0, 0))
            
            info = f"Score: {self.score} | Keys: {self.player.keys_held}/{self.num_keys} | Battery: {int(self.player.battery)}%"
            self.screen.blit(self.font_s.render(info, True, WHITE), (10, 10))

        elif self.state == "GAME_OVER":
            if self.assets["jumpscare_img"]:
                self.screen.blit(self.assets["jumpscare_img"], (0,0))
            else:
                self.screen.fill(RED)
            txt = self.font_m.render(f"CAUGHT! Score: {self.score}, press R to restart", True, BLACK)
            self.screen.blit(txt, (WIDTH//2 - txt.get_width()//2, HEIGHT - 100))

        pygame.display.flip()

    def run(self):
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        pygame.quit()

if __name__ == "__main__":
    game = Game()
    game.run()