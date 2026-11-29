from abc import ABC, abstractmethod

from constants import (
    BOOST_SPEED,
    COLOR_BLOCK_BOOST,
    COLOR_BLOCK_CHECKPOINT,
    COLOR_BLOCK_FINISH,
    COLOR_BLOCK_START,
)


class Block(ABC):
    """Bloc posé sur une case du circuit (départ, boost, ...)."""

    color = (255, 255, 255)
    label = ""
    image_name = ""

    def __init__(self, col: int, row: int):
        self.col = col
        self.row = row

    @abstractmethod
    def on_car_enter(self, car) -> None:
        """Effet du bloc quand une voiture arrive sur sa case."""


class StartBlock(Block):
    """Position de départ d'un joueur."""

    color = COLOR_BLOCK_START
    image_name = "start.png"

    def __init__(self, col: int, row: int, player_id: int):
        super().__init__(col, row)
        self.player_id = player_id
        self.label = str(player_id)

    def on_car_enter(self, car) -> None:
        pass  # pas d'effet pendant la course


class BoostBlock(Block):
    """Donne un coup d'accélération à la voiture."""

    color = COLOR_BLOCK_BOOST
    label = "B"
    image_name = "boost.png"

    def on_car_enter(self, car) -> None:
        car.speed += BOOST_SPEED


class CheckpointBlock(Block):
    """Checkpoint que la voiture doit passer avant la ligne d'arrivée.

    Un même checkpoint peut couvrir plusieurs cases : elles ont alors
    le même index.
    """

    color = COLOR_BLOCK_CHECKPOINT
    image_name = "checkpoint.png"

    def __init__(self, col: int, row: int, index: int):
        super().__init__(col, row)
        self.index = index
        self.label = f"C{index}"

    def on_car_enter(self, car) -> None:
        car.checkpoints_passed.add(self.index)
        car.last_checkpoint = (self.col, self.row)
        car.last_checkpoint_angle = car.angle


class FinishLineBlock(Block):
    """Ligne d'arrivée : compte un tour si tous les checkpoints sont passés."""

    color = COLOR_BLOCK_FINISH
    label = "L"
    image_name = "finish.png"

    def __init__(self, col: int, row: int, checkpoint_count: int):
        super().__init__(col, row)
        self.checkpoint_count = checkpoint_count

    def on_car_enter(self, car) -> None:
        if len(car.checkpoints_passed) == self.checkpoint_count:
            car.laps += 1
            car.checkpoints_passed.clear()
            car.last_checkpoint = (self.col, self.row)
            car.last_checkpoint_angle = car.angle
