import os

ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets")

WINDOW_WIDTH = 1024
WINDOW_HEIGHT = 768
FPS = 60

TILE_SIZE = 64
GRID_COLS = 16
GRID_ROWS = 12

# Voiture
CAR_ACCELERATION = 0.05
CAR_WIDTH = 30
CAR_HEIGHT = 50

CAR_BRAKE_DECELERATION = 0.12
CAR_REVERSE_ACCELERATION = 0.04
CAR_MAX_REVERSE_SPEED = 2.5
CAR_TURN_SPEED = 3.0

# Frottements et dérapage (valeurs par défaut, hors terrain)
AIR_FRICTION = 0.0018
ROLLING_FRICTION = 0.004
CAR_STOP_SPEED = 0.003           # en dessous, la voiture s'arrête
DEFAULT_DRIFT_THRESHOLD = 32.0   # seuil de déclenchement du dérapage
DEFAULT_GRIP_ALIGN = 0.25        # réalignement rapide hors dérapage
DEFAULT_DRIFT_ALIGN = 0.06       # réalignement lent en dérapage
DEFAULT_DRIFT_FRICTION = 0.025   # frottement en plus pendant le dérapage

# Physique de chaque terrain : traction, seuil, frottement et réalignement en dérapage
ROAD_TRACTION = 1.0
ROAD_DRIFT_THRESHOLD = 32.0
ROAD_DRIFT_FRICTION = 0.030
ROAD_DRIFT_ALIGN = 0.06

GRASS_TRACTION = 0.65
GRASS_DRIFT_THRESHOLD = 18.0
GRASS_DRIFT_FRICTION = 0.024
GRASS_DRIFT_ALIGN = 0.055

DIRT_TRACTION = 0.60
DIRT_DRIFT_THRESHOLD = 11.0
DIRT_DRIFT_FRICTION = 0.014
DIRT_DRIFT_ALIGN = 0.045

ICE_TRACTION = 0.35
ICE_DRIFT_THRESHOLD = 3.0
ICE_DRIFT_FRICTION = 0.001
ICE_DRIFT_ALIGN = 0.018

# Blocs
BOOST_SPEED = 3.0  # vitesse ajoutée par un boost
DEFAULT_LAPS = 3   # nombre de tours pour gagner
COUNTDOWN_FRAMES = 4 * FPS # Duree du countdown

# Menu
MAX_NAME_LENGTH = 12  # nombre maximal de caractères d'un nom


class GameState:
    """États possibles du jeu."""

    MENU = "menu"
    RACING = "racing"


# Couleurs de l'interface
COLOR_BG = (15, 15, 25)
COLOR_TEXT = (240, 240, 240)
COLOR_TEXT_DIM = (140, 140, 165)  # texte secondaire
COLOR_ACCENT = (255, 200, 0)
COLOR_PANEL = (30, 30, 50)
COLOR_PANEL_BORDER = (60, 60, 100)
COLOR_PLAYER_1 = (235, 65, 65)
COLOR_PLAYER_2 = (65, 145, 245)
COLOR_MENU_LEFT = (180, 55, 75)    # fond du menu côté joueur 1
COLOR_MENU_RIGHT = (45, 95, 175)   # fond du menu côté joueur 2
COLOR_BLOCK_START = (110, 110, 120)
COLOR_BLOCK_BOOST = (240, 160, 40)
COLOR_BLOCK_CHECKPOINT = (60, 170, 90)
COLOR_BLOCK_FINISH = (225, 225, 225)
COLOR_HUD_MISSING = (110, 110, 120)  # checkpoint pas encore passé
