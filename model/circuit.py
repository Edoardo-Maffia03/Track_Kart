from model.block import StartBlock, CheckpointBlock
from model.road_tile import RoadTile
from model.grass_tile import GrassTile
from model.ice_tile import IceTile
from model.dirt_tile import DirtTile
from model.void_tile import VoidTile
from constants import DEFAULT_LAPS, TILE_SIZE

Tile = RoadTile | GrassTile | DirtTile | VoidTile | IceTile  # n'importe quel type de case


class Circuit:
    """Grille de cases du circuit et nombre de tours à faire."""

    def __init__(self, grid: list[list[Tile]], laps_required: int = DEFAULT_LAPS):
        self.grid = grid
        self.laps_required = laps_required
        self.rows = len(grid)
        self.cols = len(grid[0]) if grid else 0

    def get_tile(self, col: int, row: int) -> Tile | None:
        """Renvoie la case (col, row), ou None en dehors de la carte."""
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.grid[row][col]
        return None

    def get_tile_at_pixel(self, px: float, py: float) -> Tile | None:
        """Renvoie la case qui contient le point (px, py) en pixels."""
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

    def get_checkpoint_indexes(self) -> list[int]:
        """Renvoie les numéros des checkpoints du circuit, triés."""
        indexes = set()
        for row in self.grid:
            for tile in row:
                if isinstance(tile.block, CheckpointBlock):
                    indexes.add(tile.block.index)
        return sorted(indexes)


# Cartes des terrains, une lettre par case :
# "R" route, "G" herbe, "D" terre, "I" glace, "V" vide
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

# Cartes des blocs, de même taille :
# "." rien, "1"/"2" départ des joueurs, "L" arrivée, "B" boost,
# "a", "b", "c"... checkpoints 1, 2, 3...
CIRCUIT_1_BLOCKS = [
    "................",
    "...L1....B......",
    "...L2....B......",
    ".............aa.",
    "................",
    "................",
    ".cc.............",
    "........bb......",
    "................",
    "................",
    "................",
    "................",
]


# Le Gouffre : un pont de glace au-dessus du vide sert de raccourci risqué ;
# le chemin du bas, en terre et avec un boost, est plus long mais sûr.
# Les deux chemins passent par les mêmes checkpoints.
CIRCUIT_2 = [
    "GGGGGGGGGGGGGGGG",
    "GGRRRRRRRRDRRRGG",
    "GRRRRRRRRRRDRRRG",
    "GRRVVVVVVVVVVRRG",
    "GRRVVVVVVVVVVRRG",
    "GDRIIIIRRIIIIRRG",
    "GRRIIIIDRIIIIRRG",
    "GDRVVVVVVVVVVRDG",
    "GRRVVVVVVVVVVRRG",
    "GRRDDDDDDDDDDRDG",
    "GGRDDDDDDDDDDDGG",
    "GGGGGGGGGGGGGGGG",
]

CIRCUIT_2_BLOCKS = [
    "................",
    "....L1..a.......",
    "....L2..a.......",
    ".cc..........bb.",
    "................",
    "................",
    "................",
    "................",
    "................",
    ".......B........",
    "................",
    "................",
]

# Circuits proposés dans le menu
CIRCUITS = [
    {"name": "Classique", "terrain": CIRCUIT_1, "blocks": CIRCUIT_1_BLOCKS},
    {"name": "Le Gouffre", "terrain": CIRCUIT_2, "blocks": CIRCUIT_2_BLOCKS},
]
