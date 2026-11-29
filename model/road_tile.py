import pygame
from constants import (
    ROAD_DRIFT_ALIGN,
    ROAD_DRIFT_FRICTION,
    ROAD_DRIFT_THRESHOLD,
    ROAD_TRACTION,
    TILE_SIZE,
)
from model.block import Block
#tile size is 64 which means chaque case mesure 64x64 pixels
#class RoadTile represente une seule case du circuit
class RoadTile:

    def __init__(self, col: int, row: int, block: Block | None = None):  #on initialise chaque case
        self.col = col
        self.row = row
        self.block = block
        self.sprite: pygame.Surface | None = None
        # Route : traction élevée, dérapage difficile, forts frottements en dérapage
        self.traction = ROAD_TRACTION
        self.drift_threshold = ROAD_DRIFT_THRESHOLD
        self.drift_friction = ROAD_DRIFT_FRICTION
        self.drift_align = ROAD_DRIFT_ALIGN

    def get_sprite(self, tile_size: int = TILE_SIZE) -> pygame.Surface:  #pour obtenir l'image de la case
        if self.sprite and self.sprite.get_width() == tile_size: #we check if it already exists and if it has the right size
            return self.sprite #if yes, we use it
        surface = pygame.Surface((tile_size, tile_size)) # creer surface graphique
        surface.fill((80, 80, 90)) #remplir avec la couleur grey
        pygame.draw.rect(surface, (60, 60, 70), surface.get_rect(), 2)

        self.sprite = surface #save the image then return it
        return self.sprite
    
