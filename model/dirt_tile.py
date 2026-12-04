
from constants import (
    DIRT_DRIFT_ALIGN,
    DIRT_DRIFT_FRICTION,
    DIRT_DRIFT_THRESHOLD,
    DIRT_TRACTION,
)


class DirtTile:
    """Case de terre."""

    def __init__(self, col: int, row: int):
        self.col = col
        self.row = row
        self.block = None  # bloc posé sur la case, ou None
        # Terre : traction moyenne, dérapage très facile, frottements intermédiaires
        self.traction = DIRT_TRACTION
        self.drift_threshold = DIRT_DRIFT_THRESHOLD
        self.drift_friction = DIRT_DRIFT_FRICTION
        self.drift_align = DIRT_DRIFT_ALIGN
