import os
import pygame
import math
from model.car_models import CAR_MODELS, make_car_sprite
from constants import (
    ASSETS_DIR,
    CAR_ACCELERATION,
    CAR_BRAKE_DECELERATION,
    CAR_HEIGHT,
    CAR_MAX_REVERSE_SPEED,
    CAR_REVERSE_ACCELERATION,
    CAR_TURN_SPEED,
    CAR_WIDTH,
    AIR_FRICTION,
    CAR_STOP_SPEED,
    DEFAULT_DRIFT_ALIGN,
    DEFAULT_DRIFT_FRICTION,
    DEFAULT_DRIFT_THRESHOLD,
    DEFAULT_GRIP_ALIGN,
    ROLLING_FRICTION,
    TILE_SIZE,
    COLOR_PLAYER_1,
)


class Car:

    def __init__(
        self,
        start_col: int,
        start_row: int,
        player_id: int = 1,
        color: tuple[int, int, int] = COLOR_PLAYER_1,
        car_model: dict | None = None,

    ):
        if car_model is None:
            car_model = CAR_MODELS[0]  # voiture par defaut
        self.car_model = car_model  # modele choisi
        self.acceleration = car_model["acceleration"]  # acceleration de cette voiture
        self.player_id = player_id
        self.color = color
        self.x = start_col * TILE_SIZE + TILE_SIZE // 2
        self.y = start_row * TILE_SIZE + TILE_SIZE // 2
        self.speed: float = 0.0
        self.angle: float = 0.0
        self.velocity_angle: float = 0.0
        self.is_drifting: bool = False
        self.current_tile = None  # case où se trouve la voiture
        self.laps: int = 0
        self.checkpoints_passed: set[int] = set()  # checkpoints passés pendant ce tour
        self.start_pos: tuple[int, int] = (start_col, start_row)
        self.last_checkpoint: tuple[int, int] | None = None  # (col, row) du dernier checkpoint
        self.last_checkpoint_angle: float = 0.0
        self.sprite = self.build_sprite()

    def accelerate(self) -> None:
        # Accélère la voiture selon le coefficient de traction du terrain.
        traction = self.current_tile.traction if self.current_tile is not None else 1.0
        self.speed += self.acceleration * traction # acceleration depending on  modele 

    def respawn(self) -> None:
        # Téléporte la voiture au dernier point de passage (ou au départ) avec une vitesse nulle.
        col, row = self.last_checkpoint if self.last_checkpoint is not None else self.start_pos
        self.x = col * TILE_SIZE + TILE_SIZE // 2
        self.y = row * TILE_SIZE + TILE_SIZE // 2
        self.speed = 0.0
        self.angle = self.last_checkpoint_angle
        self.velocity_angle = self.angle
        self.is_drifting = False

    def update_position(self) -> None:
        # Met à jour le dérapage, les frottements et la position selon le terrain.
        tile = self.current_tile
        drift_threshold = tile.drift_threshold if tile is not None else DEFAULT_DRIFT_THRESHOLD
        drift_align = tile.drift_align if tile is not None else DEFAULT_DRIFT_ALIGN
        drift_friction = tile.drift_friction if tile is not None else DEFAULT_DRIFT_FRICTION

        # Écart angulaire ramené dans [-180°, +180°] entre orientation et vitesse
        angle_diff = (self.angle - self.velocity_angle + 180) % 360 - 180
        drift_metric = abs(angle_diff) * abs(self.speed)

        # Déclenchement et sortie automatiques du dérapage
        if abs(self.speed) < 0.5:
            self.is_drifting = False
            self.velocity_angle = self.angle
        elif not self.is_drifting:
            if drift_metric > drift_threshold:
                self.is_drifting = True
        else:
            if abs(angle_diff) < 5.0 and drift_metric < drift_threshold * 0.7:
                self.is_drifting = False

        # Réalignement progressif de la direction de vitesse vers l'orientation
        align_rate = drift_align if self.is_drifting else DEFAULT_GRIP_ALIGN
        self.velocity_angle = (self.velocity_angle + angle_diff * align_rate) % 360

        #Frottements de l'air: roulement ; frottements de dérapage
        if self.speed > 0.0:
            drag = AIR_FRICTION * self.speed * self.speed + ROLLING_FRICTION * self.speed
            if self.is_drifting:
                drag += drift_friction * self.speed * (abs(angle_diff) / 45.0)
            self.speed = max(0.0, self.speed - drag)
        elif self.speed < 0.0:
            abs_speed = abs(self.speed)
            drag = AIR_FRICTION * abs_speed * abs_speed + ROLLING_FRICTION * abs_speed
            if self.is_drifting:
                drag += drift_friction * abs_speed * (abs(angle_diff) / 45.0)
            self.speed = min(0.0, self.speed + drag)

        # Arret voiture à très faible vitesse
        if abs(self.speed) < CAR_STOP_SPEED:
            self.speed = 0.0

        # Déplacement selon la direction réelle de la vitesse (velocity_angle)
        rad = math.radians(self.velocity_angle)
        self.x += self.speed * math.cos(rad)
        self.y -= self.speed * math.sin(rad)

    def build_sprite(self) -> pygame.Surface:
        return make_car_sprite(self.car_model) # image of my chosen model

    def get_rotated_sprite(self) -> tuple[pygame.Surface, pygame.Rect]:
        rotated = pygame.transform.rotate(self.sprite, self.angle - 90) #90 parce que l'avant de la voiture est pointé vers le haut ( de base ), mtn elle a la meme direction que le mouvement
        rect = rotated.get_rect(center=(int(self.x), int(self.y)))
        return rotated, rect

    def brake_or_reverse(self) -> None:
        """Freine si la voiture avance, sinon marche arrière plafonnée."""
        traction = self.current_tile.traction if self.current_tile is not None else 1.0
        if self.speed > 0.0:
            self.speed = max(0.0, self.speed - CAR_BRAKE_DECELERATION * traction)
        else:
            self.speed = max(-CAR_MAX_REVERSE_SPEED, self.speed - CAR_REVERSE_ACCELERATION * traction)

    def turn_left(self) -> None:   #la tourne a gauche augmente l'angle
        if self.speed > 0: 
            self.angle += CAR_TURN_SPEED
        elif self.speed < 0:
            self.angle -= CAR_TURN_SPEED

    def turn_right(self) -> None: #la tourne à droite diminue l'angle
        if self.speed > 0:
            self.angle -= CAR_TURN_SPEED
        elif self.speed < 0:
            self.angle += CAR_TURN_SPEED