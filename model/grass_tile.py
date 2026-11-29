import pygame
from constants import (
    GRASS_DRIFT_ALIGN,
    GRASS_DRIFT_FRICTION,
    GRASS_DRIFT_THRESHOLD,
    GRASS_TRACTION,
    TILE_SIZE,
)
#tile size is 64 which means chaque case mesure 64x64 pixels
#class RoadTile represente une seule case du circuit
class GrassTile:

    def __init__(self, col: int, row: int):  #on initialise chaque case
        self.col = col
        self.row = row
        self.block = None  # bloc posé sur la case (départ, boost, ...)
        self.sprite: pygame.Surface | None = None
        # Herbe : traction moyenne, dérapage facile, frottements importants
        self.traction = GRASS_TRACTION
        self.drift_threshold = GRASS_DRIFT_THRESHOLD
        self.drift_friction = GRASS_DRIFT_FRICTION
        self.drift_align = GRASS_DRIFT_ALIGN

    def get_sprite(self, tile_size: int = TILE_SIZE) -> pygame.Surface:  #pour obtenir l'image de la case
        if self.sprite and self.sprite.get_width() == tile_size: #we check if it already exists and if it has the right size
            return self.sprite #if yes, we use it
        surface = pygame.Surface((tile_size, tile_size)) # creer surface graphique
        surface.fill((40,150, 60)) #remplir avec la couleur green
        pygame.draw.rect(surface, (60, 60, 70), surface.get_rect(), 2)

        self.sprite = surface #save the image then return it
        return self.sprite