import os
import pygame
from constants import ASSETS_DIR

# Voitures proposées dans le menu.
# "color" : None garde l'image d'origine, sinon l'image est recolorée.
CAR_MODELS = [
    {"name": "Renault Clio", "acceleration": 0.050, "image": "car_1.png",
     "color": None, "size": (30, 50)},
    {"name": "BMW M3", "acceleration": 0.045, "image": "car_2.png",
     "color": None, "size": (30, 50)},
    {"name": "Ferrari F40", "acceleration": 0.070, "image": "car_1.png",
     "color": (255, 210, 40), "size": (26, 46)},
    {"name": "Mercedes G-Class", "acceleration": 0.032, "image": "car_1.png",
     "color": (80, 170, 80), "size": (36, 56)},
    {"name": "Porsche 911", "acceleration": 0.055, "image": "car_1.png",
     "color": (235, 120, 225), "size": (30, 48)},
]


def make_car_sprite(car_model: dict) -> pygame.Surface:
    """Charge l'image d'un modèle de voiture, la recolore si besoin et la met à sa taille."""
    path = os.path.join(ASSETS_DIR, car_model["image"])
    img = pygame.image.load(path)

    if pygame.display.get_surface() is not None:
        img = img.convert_alpha()

    if car_model["color"] is not None:
        # Passage en gris éclairci, puis multiplication par la nouvelle couleur
        img = pygame.transform.grayscale(img)
        img.fill((90, 90, 90), special_flags=pygame.BLEND_RGB_ADD)
        r, g, b = car_model["color"]
        img.fill((r, g, b, 255), special_flags=pygame.BLEND_RGBA_MULT)

    return pygame.transform.smoothscale(img, car_model["size"])
