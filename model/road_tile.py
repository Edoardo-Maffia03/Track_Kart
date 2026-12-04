
from constants import (
    ROAD_DRIFT_ALIGN,
    ROAD_DRIFT_FRICTION,
    ROAD_DRIFT_THRESHOLD,
    ROAD_TRACTION,
)
from model.block import Block


class RoadTile:
    """Case de route."""

    def __init__(self, col: int, row: int, block: Block | None = None):
        self.col = col
        self.row = row
        self.block = block  # bloc posé sur la case, ou None
        # Route : traction élevée, dérapage difficile, forts frottements en dérapage
        self.traction = ROAD_TRACTION
        self.drift_threshold = ROAD_DRIFT_THRESHOLD
        self.drift_friction = ROAD_DRIFT_FRICTION
        self.drift_align = ROAD_DRIFT_ALIGN
