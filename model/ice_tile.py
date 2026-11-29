
from constants import (
    ICE_DRIFT_ALIGN,
    ICE_DRIFT_FRICTION,
    ICE_DRIFT_THRESHOLD,
    ICE_TRACTION,
)
#tile size is 64 which means chaque case mesure 64x64 pixels
#class RoadTile represente une seule case du circuit
class IceTile:

    def __init__(self, col: int, row: int):  #on initialise chaque case
        self.col = col
        self.row = row
        self.block = None  # bloc posé sur la case (départ, boost, ...)
        # Glace : faible traction, dérapage quasi systématique, très peu de frottements
        self.traction = ICE_TRACTION
        self.drift_threshold = ICE_DRIFT_THRESHOLD
        self.drift_friction = ICE_DRIFT_FRICTION
        self.drift_align = ICE_DRIFT_ALIGN

