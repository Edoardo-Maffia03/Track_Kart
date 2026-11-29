from model.block import StartBlock, CheckpointBlock
from model.road_tile import RoadTile
from model.grass_tile import GrassTile
from model.ice_tile import IceTile
from model.dirt_tile import DirtTile
from model.void_tile import VoidTile
Tile=RoadTile|GrassTile|DirtTile|VoidTile|IceTile
from constants import DEFAULT_LAPS, TILE_SIZE


class Circuit:

    def __init__(self, grid: list[list[Tile]], laps_required: int = DEFAULT_LAPS):
        self.grid = grid
        self.laps_required = laps_required
        self.rows = len(grid)
        self.cols = len(grid[0]) if grid else 0

    def get_tile(self, col: int, row: int) -> Tile | None:
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.grid[row][col]
        return None

    def get_tile_at_pixel(self, px: float, py: float) -> Tile | None:
        col = int(px // TILE_SIZE)
        row = int(py // TILE_SIZE)
        return self.get_tile(col, row)

    def get_start_block(self, player_id: int) -> StartBlock | None:
        """Renvoie le bloc de départ du joueur, ou None s'il n'y en a pas."""
        for row in self.grid:
            for tile in row:
                if isinstance(tile.block, StartBlock) and tile.block.player_id == player_id:
                    return tile.block
        return None

    def checkpoint_count(self) -> int:
        """Renvoie le nombre de checkpoints distincts présents sur le circuit."""
        indices = {
            tile.block.index
            for row in self.grid
            for tile in row
            if isinstance(tile.block, CheckpointBlock)
        }
        return len(indices)

    def get_checkpoint_indexes(self) -> list[int]:
        """Numéros des checkpoints du circuit, triés (ex : [1, 2, 3])."""
        indexes = set()
        for row in self.grid:
            for tile in row:
                if isinstance(tile.block, CheckpointBlock):
                    indexes.add(tile.block.index)
        return sorted(indexes)

    def pixel_width(self) -> int:
        return self.cols * TILE_SIZE

    def pixel_height(self) -> int:
        return self.rows * TILE_SIZE

    

CIRCUIT_1 = [
"GGGGGGGGGGGGGGGG",
"GGRRRRRRRRRRRRGG",
"GRRRRRRRRRRRRRRG",
"GRRGGGGGGGGGGIIG",
"GRRGVVGGGGGGGIIG",
"GRRGVVGGIIIIIIIG",
"GRRGGGGGIIIIIIGG",
"GRRGGGGGRRGGGGGG",
"GRRGGVVGRRGGVVGG",
"GRRDDDDDDDGGGGGG",
"GGRDDDDDDDGGVVGG",
"GGGGGGGGGGGGGGGG",
]

