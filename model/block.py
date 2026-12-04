from abc import ABC, abstractmethod

from constants import (
    BOOST_SPEED,
)


class Block(ABC):
    """Bloc posé sur une case du circuit (départ, boost, checkpoint, arrivée)."""

    image_name = ""  # image dans assets/

    def __init__(self, col: int, row: int):
        self.col = col
        self.row = row

    @abstractmethod
    def on_car_enter(self, car) -> None:
        """Applique l'effet du bloc quand une voiture entre sur sa case."""


class StartBlock(Block):
    """Case de départ d'un joueur."""

    image_name = "start.png"

    def __init__(self, col: int, row: int, player_id: int):
        super().__init__(col, row)
        self.player_id = player_id

    def on_car_enter(self, car) -> None:
        """Ne fait rien : le départ sert seulement à placer la voiture."""


class BoostBlock(Block):
    """Bloc qui donne un coup de vitesse."""

    image_name = "boost.png"

    def on_car_enter(self, car) -> None:
        """Ajoute BOOST_SPEED à la vitesse de la voiture."""
        car.speed += BOOST_SPEED


class CheckpointBlock(Block):
    """Checkpoint à passer avant la ligne d'arrivée.

    Un checkpoint peut couvrir plusieurs cases : elles ont alors le même index.
    """

    image_name = "checkpoint.png"

    def __init__(self, col: int, row: int, index: int):
        super().__init__(col, row)
        self.index = index

    def on_car_enter(self, car) -> None:
        """Valide le checkpoint et le garde comme point de réapparition."""
        car.checkpoints_passed.add(self.index)
        car.last_checkpoint = (self.col, self.row)
        car.last_checkpoint_angle = car.angle


class FinishLineBlock(Block):
    """Ligne d'arrivée."""

    image_name = "finish.png"

    def __init__(self, col: int, row: int, checkpoint_count: int):
        super().__init__(col, row)
        self.checkpoint_count = checkpoint_count

    def on_car_enter(self, car) -> None:
        """Compte un tour si tous les checkpoints du tour ont été passés."""
        if len(car.checkpoints_passed) == self.checkpoint_count:
            car.laps += 1
            car.checkpoints_passed.clear()
            car.last_checkpoint = (self.col, self.row)
            car.last_checkpoint_angle = car.angle
