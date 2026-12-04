import pygame
import math
from model.car_models import CAR_MODELS, make_car_sprite
from constants import (
    CAR_BRAKE_DECELERATION,
    CAR_MAX_REVERSE_SPEED,
    CAR_REVERSE_ACCELERATION,
    CAR_TURN_SPEED,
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
    """Voiture d'un joueur : position, vitesse, dérapage et progression dans la course."""

    def __init__(
        self,
        start_col: int,
        start_row: int,
        player_id: int = 1,
        color: tuple[int, int, int] = COLOR_PLAYER_1,
        car_model: dict | None = None,
    ):
        if car_model is None:
            car_model = CAR_MODELS[0]  # modèle par défaut
        self.car_model = car_model
        self.acceleration = car_model["acceleration"]  # dépend du modèle
        self.player_id = player_id
        self.color = color
        self.x = start_col * TILE_SIZE + TILE_SIZE // 2
        self.y = start_row * TILE_SIZE + TILE_SIZE // 2
        self.speed: float = 0.0
        self.angle: float = 0.0
        self.velocity_angle: float = 0.0  # direction réelle du déplacement
        self.is_drifting: bool = False
        self.current_tile = None  # case où se trouve la voiture
        self.laps: int = 0
        self.checkpoints_passed: set[int] = set()  # checkpoints passés pendant ce tour
        self.start_pos: tuple[int, int] = (start_col, start_row)  # (col, row) de départ
        self.last_checkpoint: tuple[int, int] | None = None  # (col, row) du dernier checkpoint
        self.last_checkpoint_angle: float = 0.0  # orientation au moment du checkpoint
        self.sprite = self.build_sprite()

    def accelerate(self) -> None:
        """Accélère selon le modèle de la voiture et la traction du terrain."""
        traction = self.current_tile.traction if self.current_tile is not None else 1.0
        self.speed += self.acceleration * traction

    def respawn(self) -> None:
        """Replace la voiture, arrêtée, sur son dernier checkpoint (ou son départ)."""
        col, row = self.last_checkpoint if self.last_checkpoint is not None else self.start_pos
        self.x = col * TILE_SIZE + TILE_SIZE // 2
        self.y = row * TILE_SIZE + TILE_SIZE // 2
        self.speed = 0.0
        self.angle = self.last_checkpoint_angle
        self.velocity_angle = self.angle
        self.is_drifting = False

    def update_position(self) -> None:
        """Met à jour le dérapage, les frottements et la position selon le terrain."""
        tile = self.current_tile
        drift_threshold = tile.drift_threshold if tile is not None else DEFAULT_DRIFT_THRESHOLD
        drift_align = tile.drift_align if tile is not None else DEFAULT_DRIFT_ALIGN
        drift_friction = tile.drift_friction if tile is not None else DEFAULT_DRIFT_FRICTION

        # Écart entre orientation et direction du déplacement, ramené entre -180 et 180 degrés
        angle_diff = (self.angle - self.velocity_angle + 180) % 360 - 180
        drift_metric = abs(angle_diff) * abs(self.speed)

        # Début et fin automatiques du dérapage
        if abs(self.speed) < 0.5:
            self.is_drifting = False
            self.velocity_angle = self.angle
        elif not self.is_drifting:
            if drift_metric > drift_threshold:
                self.is_drifting = True
        else:
            if abs(angle_diff) < 5.0 and drift_metric < drift_threshold * 0.7:
                self.is_drifting = False

        # La direction du déplacement rejoint peu à peu l'orientation (plus lentement en dérapage)
        align_rate = drift_align if self.is_drifting else DEFAULT_GRIP_ALIGN
        self.velocity_angle = (self.velocity_angle + angle_diff * align_rate) % 360

        # Frottements de l'air et de roulement, plus ceux du dérapage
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

        # Arrêt complet à très faible vitesse
        if abs(self.speed) < CAR_STOP_SPEED:
            self.speed = 0.0

        # Déplacement selon la direction réelle (velocity_angle), pas l'orientation
        rad = math.radians(self.velocity_angle)
        self.x += self.speed * math.cos(rad)
        self.y -= self.speed * math.sin(rad)

    def build_sprite(self) -> pygame.Surface:
        """Renvoie l'image du modèle de voiture choisi."""
        return make_car_sprite(self.car_model)

    def get_rotated_sprite(self) -> tuple[pygame.Surface, pygame.Rect]:
        """Renvoie l'image tournée selon l'orientation et son rectangle centré sur la voiture."""
        # -90 car l'image de la voiture pointe vers le haut
        rotated = pygame.transform.rotate(self.sprite, self.angle - 90)
        rect = rotated.get_rect(center=(int(self.x), int(self.y)))
        return rotated, rect

    def brake_or_reverse(self) -> None:
        """Freine si la voiture avance, sinon marche arrière plafonnée."""
        traction = self.current_tile.traction if self.current_tile is not None else 1.0
        if self.speed > 0.0:
            self.speed = max(0.0, self.speed - CAR_BRAKE_DECELERATION * traction)
        else:
            self.speed = max(-CAR_MAX_REVERSE_SPEED,
                             self.speed - CAR_REVERSE_ACCELERATION * traction)

    def turn_left(self) -> None:
        """Tourne à gauche (l'angle augmente) ; inversé en marche arrière."""
        if self.speed > 0:
            self.angle += CAR_TURN_SPEED
        elif self.speed < 0:
            self.angle -= CAR_TURN_SPEED

    def turn_right(self) -> None:
        """Tourne à droite (l'angle diminue) ; inversé en marche arrière."""
        if self.speed > 0:
            self.angle -= CAR_TURN_SPEED
        elif self.speed < 0:
            self.angle += CAR_TURN_SPEED
