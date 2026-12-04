
from constants import (
    GRASS_DRIFT_ALIGN,
    GRASS_DRIFT_FRICTION,
    GRASS_DRIFT_THRESHOLD,
    GRASS_TRACTION,
)


class GrassTile:
    """Case d'herbe."""

    def __init__(self, col: int, row: int):
        self.col = col
        self.row = row
        self.block = None  # bloc posé sur la case, ou None
        # Herbe : traction moyenne, dérapage facile, frottements importants
        self.traction = GRASS_TRACTION
        self.drift_threshold = GRASS_DRIFT_THRESHOLD
        self.drift_friction = GRASS_DRIFT_FRICTION
        self.drift_align = GRASS_DRIFT_ALIGN
