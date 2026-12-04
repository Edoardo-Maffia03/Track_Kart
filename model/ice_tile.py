
from constants import (
    ICE_DRIFT_ALIGN,
    ICE_DRIFT_FRICTION,
    ICE_DRIFT_THRESHOLD,
    ICE_TRACTION,
)


class IceTile:
    """Case de glace."""

    def __init__(self, col: int, row: int):
        self.col = col
        self.row = row
        self.block = None  # bloc posé sur la case, ou None
        # Glace : faible traction, dérapage quasi systématique, très peu de frottements
        self.traction = ICE_TRACTION
        self.drift_threshold = ICE_DRIFT_THRESHOLD
        self.drift_friction = ICE_DRIFT_FRICTION
        self.drift_align = ICE_DRIFT_ALIGN
