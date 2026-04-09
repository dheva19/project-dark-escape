import pygame
from settings import WIDTH, HEIGHT

def load_assets():
    pygame.mixer.init()
    assets = {"music": None, "jumpscare_sound": None, "jumpscare_img": None}
    try:
        pygame.mixer.music.load("assets/music.mp3")
        pygame.mixer.music.set_volume(0.4)
        assets["jumpscare_sound"] = pygame.mixer.Sound("assets/jumpscare.mp3")
        img = pygame.image.load("assets/jumpscare.png").convert()
        assets["jumpscare_img"] = pygame.transform.scale(img, (WIDTH, HEIGHT))
    except Exception as e:
        print(f"Peringatan: Beberapa aset tidak ditemukan: {e}")
    return assets