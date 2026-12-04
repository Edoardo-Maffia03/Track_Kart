from constants import (
    COLOR_PLAYER_1,
    COLOR_PLAYER_2,
    GameState, FPS, COUNTDOWN_FRAMES,
)
from model.block import BoostBlock, CheckpointBlock, FinishLineBlock, StartBlock
from model.car import Car
from model.circuit import Circuit, CIRCUITS
from model.road_tile import RoadTile
from model.grass_tile import GrassTile
from model.ice_tile import IceTile
from model.dirt_tile import DirtTile
from model.void_tile import VoidTile
from model.car_models import CAR_MODELS


class GameModel:
    """État complet du jeu : menu, circuit, voitures et résultat de la course."""

    def __init__(self):
        self.state: str = GameState.MENU
        self.circuit: Circuit | None = None
        self.cars: list[Car] = []
        self.winner: Car | None = None
        self.circuit_index: int = 0  # circuit choisi dans CIRCUITS
        self.player1_name: str = ""
        self.player2_name: str = ""
        self.input: int = 0  # nom en cours de saisie : 0 aucun, 1 ou 2 = numéro du joueur
        self.car_choices = [0, 1]  # indice dans CAR_MODELS de la voiture de chaque joueur
        self.countdown_timer: int = 0 # en frames, 0 = pas de compte a rebours

    def load_circuit(self) -> None:
        """Construit le circuit choisi (terrains puis blocs) et place les voitures."""
        data = CIRCUITS[self.circuit_index]
        grid = []
        for row, line in enumerate(data["terrain"]):
            grid_row = []
            for col, letter in enumerate(line):
                if letter == "R":
                    grid_row.append(RoadTile(col, row))
                elif letter == "G":
                    grid_row.append(GrassTile(col, row))
                elif letter == "I":
                    grid_row.append(IceTile(col, row))
                elif letter == "D":
                    grid_row.append(DirtTile(col, row))
                elif letter == "V":
                    grid_row.append(VoidTile(col, row))
            grid.append(grid_row)
        self.place_blocks(grid, data["blocks"])

        self.circuit = Circuit(grid=grid)
        self.winner = None
        self.countdown_timer = COUNTDOWN_FRAMES
        self.spawn_cars()

    def change_circuit(self, step: int) -> None:
        """Passe au circuit suivant (step=1) ou précédent (step=-1) dans le menu."""
        self.circuit_index = (self.circuit_index + step) % len(CIRCUITS)

    def change_car(self, player_id: int, step: int) -> None:
        """Passe à la voiture suivante (step=1) ou précédente (step=-1) pour ce joueur."""
        index = player_id - 1
        self.car_choices[index] = (self.car_choices[index] + step) % len(CAR_MODELS)

    def get_car_model(self, player_id: int) -> dict:
        """Renvoie le modèle de voiture choisi par le joueur."""
        index = self.car_choices[player_id - 1]
        return CAR_MODELS[index]

    def get_circuit_name(self) -> str:
        """Renvoie le nom du circuit choisi."""
        return CIRCUITS[self.circuit_index]["name"]

    def get_player_name(self, player_id: int) -> str:
        """Renvoie le nom tapé dans le menu, ou "Joueur N" s'il est vide."""
        name = self.player1_name if player_id == 1 else self.player2_name
        return name if name else f"Joueur {player_id}"

    def place_blocks(self, grid: list[list], block_map: list[str]) -> None:
        """Pose sur la grille les blocs décrits par une carte de lettres."""
        # La ligne d'arrivée a besoin du nombre de checkpoints : on le compte d'abord
        checkpoint_letters = {letter for line in block_map for letter in line if letter.islower()}
        checkpoint_count = len(checkpoint_letters)

        for row, line in enumerate(block_map):
            for col, letter in enumerate(line):
                if letter in ("1", "2"):
                    block = StartBlock(col, row, player_id=int(letter))
                elif letter == "L":
                    block = FinishLineBlock(col, row, checkpoint_count=checkpoint_count)
                elif letter == "B":
                    block = BoostBlock(col, row)
                elif letter.islower():
                    block = CheckpointBlock(col, row, index=ord(letter) - ord("a") + 1)
                else:
                    continue
                grid[row][col].block = block

    def spawn_cars(self) -> None:
        """Place chaque voiture sur son bloc de départ."""
        colors = {1: COLOR_PLAYER_1, 2: COLOR_PLAYER_2}
        self.cars = []
        for player_id, color in colors.items():
            start = self.circuit.get_start_block(player_id)
            if start is None:
                continue
            car = Car(start.col, start.row, player_id=player_id, color=color,
                      car_model=self.get_car_model(player_id))
            car.current_tile = self.circuit.get_tile(start.col, start.row)
            self.cars.append(car)

    def is_countdown(self) -> bool:
        """True tant qu'on est sur 3, 2 ou 1 (les voitures attendent)."""
        return self.countdown_timer > FPS


    def get_countdown_text(self) -> str | None:
        """Texte a afficher au milieu de l'ecran, None quand c'est fini."""

        if self.countdown_timer > 3 * FPS:
            return "3"

        elif self.countdown_timer > 2 * FPS:
            return "2"

        elif self.countdown_timer > FPS:
            return "1"

        elif self.countdown_timer > 0:
            return "GO !"

        return None

    def update(self) -> None:
        """Avance la course d'une image et désigne le vainqueur."""
        if self.state != GameState.RACING or self.circuit is None:
            return
        if self.countdown_timer > 0:
            self.countdown_timer -= 1
        if self.is_countdown():
            return  # pas de physique avant le GO
        
        for car in self.cars:
            car.update_position()
            self.check_tile(car)
            if self.winner is None and car.laps >= self.circuit.laps_required:
                self.winner = car

    def check_tile(self, car: Car) -> None:
        """Fait réapparaître la voiture tombée dans le vide, sinon active le bloc de sa case."""
        tile = self.circuit.get_tile_at_pixel(car.x, car.y)
        if tile is None or isinstance(tile, VoidTile):
            car.respawn()
            car.current_tile = self.circuit.get_tile_at_pixel(car.x, car.y)
            return
        if tile is car.current_tile:
            return
        car.current_tile = tile
        if tile.block is not None:
            tile.block.on_car_enter(car)
