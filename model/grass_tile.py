
from constants import (
    GRASS_DRIFT_ALIGN,
    GRASS_DRIFT_FRICTION,
    GRASS_DRIFT_THRESHOLD,
    GRASS_TRACTION,
)
#tile size is 64 which means chaque case mesure 64x64 pixels
#class RoadTile represente une seule case du circuit
class GrassTile:

    def __init__(self, col: int, row: int):  #on initialise chaque case
        self.col = col
        self.row = row
        self.block = None  # bloc posé sur la case (départ, boost, ...)
        # Herbe : traction moyenne, dérapage facile, frottements importants
        self.traction = GRASS_TRACTION
        self.drift_threshold = GRASS_DRIFT_THRESHOLD
        self.drift_friction = GRASS_DRIFT_FRICTION
        self.drift_align = GRASS_DRIFT_ALIGN