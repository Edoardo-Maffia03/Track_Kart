
from constants import (
    ROAD_DRIFT_ALIGN,
    ROAD_DRIFT_FRICTION,
    ROAD_DRIFT_THRESHOLD,
    ROAD_TRACTION,
)
from model.block import Block
#tile size is 64 which means chaque case mesure 64x64 pixels
#class RoadTile represente une seule case du circuit
class RoadTile:

    def __init__(self, col: int, row: int, block: Block | None = None):  #on initialise chaque case
        self.col = col
        self.row = row
        self.block = block
        # Route : traction élevée, dérapage difficile, forts frottements en dérapage
        self.traction = ROAD_TRACTION
        self.drift_threshold = ROAD_DRIFT_THRESHOLD
        self.drift_friction = ROAD_DRIFT_FRICTION
        self.drift_align = ROAD_DRIFT_ALIGN

    
