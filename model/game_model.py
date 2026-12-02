from constants import (
    COLOR_PLAYER_1,
    COLOR_PLAYER_2,
    GameState,
)
from model.block import BoostBlock, CheckpointBlock, FinishLineBlock, StartBlock
from model.car import Car
from model.circuit import Circuit, CIRCUITS
from model.road_tile import RoadTile
from model.grass_tile import GrassTile
from model.ice_tile import IceTile
from model.dirt_tile import DirtTile
from model.void_tile import VoidTile
from model.car_models import CAR_MODELS #to access my list of cars


class GameModel:

    def __init__(self):
        self.state: str = GameState.MENU
        self.circuit: Circuit | None = None
        self.cars: list[Car] = []
        self.winner: Car | None = None
        self.circuit_index: int = 0  # circuit choisi dans CIRCUITS
        self.player1_name: str = ""
        self.player2_name: str = ""
        self.input: int = 0  # nom en cours de saisie dans le menu : 0 aucun, 1 ou 2 joueur
        self.car_choices = [0, 1]  # the chosen car by each pllayer (0 and 1: les indices of 2 cars)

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
        self.spawn_cars()

    def change_circuit(self, step: int) -> None:
        """Passe au circuit suivant (step=1) ou précédent (step=-1) dans le menu."""
        self.circuit_index = (self.circuit_index + step) % len(CIRCUITS)

    def change_car(self, player_id: int, step: int) -> None:  #permet aux joueurs de passer d'une voiture à une autre ds le menu
        index = player_id - 1  # joueur 1 = index 0, joueur 2 = index 1
        self.car_choices[index] = (self.car_choices[index] + step) % len(CAR_MODELS)

    def get_car_model(self, player_id: int) -> dict: #récup les caracteristiques de la voiture choisie par le joueur
        #player id is player nb 1 or 2
        index = self.car_choices[player_id - 1]  # the car that the player chose
        return CAR_MODELS[index]  # retourne le modele choisi 

    def get_circuit_name(self) -> str:
        """Renvoie le nom du circuit choisi."""
        return CIRCUITS[self.circuit_index]["name"]

    def get_player_name(self, player_id: int) -> str:
        """Renvoie le nom tapé dans le menu, ou « Joueur N » si le joueur n'a rien écrit."""
        name = self.player1_name if player_id == 1 else self.player2_name
        return name if name else f"Joueur {player_id}"

    def place_blocks(self, grid: list[list], block_map: list[str]) -> None:
        """Pose sur la grille les blocs décrits par une carte de lettres."""
        # Il faut connaître le nombre de checkpoints avant de créer la ligne d'arrivée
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
                      car_model=self.get_car_model(player_id) ) # recupere la voiture choisie)
            car.current_tile = self.circuit.get_tile(start.col, start.row)
            self.cars.append(car)

    def update(self) -> None:
        if self.state != GameState.RACING or self.circuit is None:
            return
        for car in self.cars:
            car.update_position()
            self.check_tile(car)
            if self.winner is None and car.laps >= self.circuit.laps_required:
                self.winner = car

    def check_tile(self, car: Car) -> None:
        """Gère le vide (case de vide ou sortie de carte) et active les blocs à l'entrée."""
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
