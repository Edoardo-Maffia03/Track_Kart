
from constants import (
    DIRT_DRIFT_ALIGN,
    DIRT_DRIFT_FRICTION,
    DIRT_DRIFT_THRESHOLD,
    DIRT_TRACTION,
)
#tile size is 64 which means chaque case mesure 64x64 pixels
#class RoadTile represente une seule case du circuit
class DirtTile:

    def __init__(self, col: int, row: int):  #on initialise chaque case
        self.col = col
        self.row = row
        self.block = None  # bloc posé sur la case (départ, boost, ...)
        # Terre : traction moyenne, dérapage très facile, frottements intermédiaires
        self.traction = DIRT_TRACTION
        self.drift_threshold = DIRT_DRIFT_THRESHOLD
        self.drift_friction = DIRT_DRIFT_FRICTION
        self.drift_align = DIRT_DRIFT_ALIGN

