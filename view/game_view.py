import os
import pygame
from constants import (
    ASSETS_DIR,
    WINDOW_WIDTH, WINDOW_HEIGHT, TILE_SIZE,
    COLOR_BG, COLOR_TEXT, COLOR_TEXT_DIM, COLOR_ACCENT, COLOR_PANEL, COLOR_PANEL_BORDER,
    COLOR_PLAYER_1, COLOR_PLAYER_2, COLOR_MENU_LEFT, COLOR_MENU_RIGHT,
    GameState
)
from model.circuit import CIRCUITS
from model.game_model import GameModel

from model.car_models import make_car_sprite

# Image de chaque type de case
TILE_IMAGES = {
    "RoadTile": "road.png",
    "GrassTile": "grass.png",
    "DirtTile": "dirt.png",
    "IceTile": "ice.png",
    "VoidTile": "void.png",
}

# Images de l'aperçu du circuit dans le menu, selon les lettres des cartes
PREVIEW_TERRAIN = {
    "R": "road.png", "G": "grass.png", "D": "dirt.png", "I": "ice.png", "V": "void.png",
}
PREVIEW_BLOCKS = {"1": "start.png", "2": "start.png", "L": "finish.png", "B": "boost.png"}
PREVIEW_TILE = 10  # taille d'une case dans l'aperçu

# Zones cliquables du menu (servent au dessin et à la détection des clics)
MENU_CX = WINDOW_WIDTH // 2
MENU_BUTTONS = {
    "circuit_prev": pygame.Rect(MENU_CX - 195, 205, 44, 44),
    "circuit_next": pygame.Rect(MENU_CX + 151, 205, 44, 44),
    "name_1": pygame.Rect(140, 400, 300, 55),
    "name_2": pygame.Rect(584, 400, 300, 55),
    "car_1_prev": pygame.Rect(145, 470, 40, 40),
    "car_1_next": pygame.Rect(395, 470, 40, 40),
    "car_2_prev": pygame.Rect(589, 470, 40, 40),
    "car_2_next": pygame.Rect(839, 470, 40, 40),
    "start": pygame.Rect(MENU_CX - 170, 590, 340, 60),
    "quit": pygame.Rect(MENU_CX - 100, 680, 200, 50),
}


class GameView:
    """Dessine le menu et la course à partir du modèle."""

    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.font = pygame.font.SysFont("Arial", 24)
        self.hud_font = pygame.font.SysFont("Arial", 18, bold=True)
        self.title_font = pygame.font.SysFont("Arial", 30, bold=True)
        self.images: dict[str, pygame.Surface] = {}  # images déjà chargées
        self.preview_images: dict[str, pygame.Surface] = {}
        self.countdown_font = pygame.font.SysFont("Arial", 130, bold=True)

    def draw(self, model: GameModel) -> None:
        """Dessine l'écran correspondant à l'état du jeu."""
        self.screen.fill(COLOR_BG)
        if model.state == GameState.MENU:
            self._draw_menu(model)
        elif model.state == GameState.RACING:
            self._draw_racing(model)
        pygame.display.flip()

    def _draw_menu(self, model: GameModel) -> None:
        """Dessine le menu : circuit, panneaux des joueurs et boutons."""
        cx = MENU_CX
        # Fond coupé en deux : côté joueur 1 et côté joueur 2
        pygame.draw.rect(self.screen, COLOR_MENU_LEFT, (0, 0, cx, WINDOW_HEIGHT))
        pygame.draw.rect(self.screen, COLOR_MENU_RIGHT, (cx, 0, cx, WINDOW_HEIGHT))

        title_surf = self.title_font.render("Jeu de course 2D", True, COLOR_ACCENT)
        self.screen.blit(title_surf, title_surf.get_rect(center=(cx, 40)))

        # Choix du circuit
        self._draw_circuit_preview(model, cx, 75)
        name_rect = pygame.Rect(cx - 145, 205, 290, 44)
        self._draw_button(name_rect, model.get_circuit_name(), COLOR_TEXT)
        self._draw_button(MENU_BUTTONS["circuit_prev"], "<", COLOR_ACCENT)
        self._draw_button(MENU_BUTTONS["circuit_next"], ">", COLOR_ACCENT)

        # Panneaux des deux joueurs
        self._draw_player_panel(model, 1, pygame.Rect(100, 290, 380, 260),
                                COLOR_PLAYER_1, "Z Q S D")
        self._draw_player_panel(model, 2, pygame.Rect(544, 290, 380, 260),
                                COLOR_PLAYER_2, "Flèches")

        self._draw_button(MENU_BUTTONS["start"], "LANCER LA COURSE (Entrée)", COLOR_ACCENT)
        self._draw_button(MENU_BUTTONS["quit"], "QUITTER", COLOR_TEXT)

    def _draw_player_panel(self, model: GameModel, player_id: int, panel: pygame.Rect,
                           color: tuple[int, int, int], keys: str) -> None:
        """Dessine le panneau d'un joueur : titre, champ du nom et choix de la voiture."""
        pygame.draw.rect(self.screen, COLOR_PANEL, panel, border_radius=15)
        pygame.draw.rect(self.screen, color, panel, 3, border_radius=15)

        title = self.font.render(f"JOUEUR {player_id}", True, color)
        self.screen.blit(title, title.get_rect(center=(panel.centerx, panel.y + 45)))

        name = model.player1_name if player_id == 1 else model.player2_name
        editing = model.input == player_id
        field = MENU_BUTTONS[f"name_{player_id}"]
        if editing:
            self._draw_button(field, name + "|", COLOR_TEXT, border=COLOR_ACCENT)
        elif name:
            self._draw_button(field, name, COLOR_TEXT)
        else:
            self._draw_button(field, "Cliquer pour écrire un nom", COLOR_TEXT_DIM)

        # Choix de la voiture
        car_model = model.get_car_model(player_id)
        self._draw_button(MENU_BUTTONS[f"car_{player_id}_prev"], "<", COLOR_ACCENT)
        self._draw_button(MENU_BUTTONS[f"car_{player_id}_next"], ">", COLOR_ACCENT)

        car_name = self.hud_font.render(car_model["name"], True, COLOR_TEXT)
        self.screen.blit(car_name, car_name.get_rect(center=(panel.centerx, 490)))
        car_img = make_car_sprite(car_model)
        car_img = pygame.transform.scale(car_img, (45, 70))  # plus grande que sur la piste
        car_rect = car_img.get_rect(center=(panel.centerx, 565))
        self.screen.blit(car_img, car_rect)

    def _draw_button(self, rect: pygame.Rect, label: str, text_color: tuple[int, int, int],
                     border: tuple[int, int, int] = COLOR_PANEL_BORDER) -> None:
        """Dessine un bouton du menu avec son texte centré."""
        pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=8)
        pygame.draw.rect(self.screen, border, rect, 2, border_radius=8)
        text = self.font.render(label, True, text_color)
        self.screen.blit(text, text.get_rect(center=rect.center))

    def get_menu_button_at(self, pos: tuple[int, int]) -> str | None:
        """Renvoie le nom du bouton du menu sous la souris, ou None."""
        for name, rect in MENU_BUTTONS.items():
            if rect.collidepoint(pos):
                return name
        return None

    def _draw_circuit_preview(self, model: GameModel, cx: int, top: int) -> None:
        """Dessine en petit le circuit choisi (terrains et blocs), centré sur cx."""
        data = CIRCUITS[model.circuit_index]
        width = len(data["terrain"][0]) * PREVIEW_TILE
        height = len(data["terrain"]) * PREVIEW_TILE
        left = cx - width // 2

        for row, (terrain_line, block_line) in enumerate(zip(data["terrain"], data["blocks"])):
            for col, (terrain, block) in enumerate(zip(terrain_line, block_line)):
                pos = (left + col * PREVIEW_TILE, top + row * PREVIEW_TILE)
                self.screen.blit(self._get_preview_image(PREVIEW_TERRAIN[terrain]), pos)
                if block.islower():
                    self.screen.blit(self._get_preview_image("checkpoint.png"), pos)
                elif block in PREVIEW_BLOCKS:
                    self.screen.blit(self._get_preview_image(PREVIEW_BLOCKS[block]), pos)

        pygame.draw.rect(self.screen, COLOR_PANEL_BORDER,
                         (left - 2, top - 2, width + 4, height + 4), 2, border_radius=4)

    def _get_preview_image(self, filename: str) -> pygame.Surface:
        """Renvoie une image de case réduite pour l'aperçu, chargée une seule fois."""
        if filename not in self.preview_images:
            self.preview_images[filename] = pygame.transform.smoothscale(
                self._get_image(filename), (PREVIEW_TILE, PREVIEW_TILE)
            )
        return self.preview_images[filename]

    def _draw_racing(self, model: GameModel) -> None:
        """Dessine le circuit, les blocs, les voitures, le HUD et l'éventuel écran de victoire."""
        if model.circuit is None:
            return

        for row_idx, row in enumerate(model.circuit.grid):
            for col_idx, tile in enumerate(row):
                x, y = col_idx * TILE_SIZE, row_idx * TILE_SIZE
                tile_img = self._get_image(TILE_IMAGES[type(tile).__name__])
                self.screen.blit(tile_img, (x, y))
                if tile.block is not None:
                    self._draw_block(tile.block, x, y)

        for car in model.cars:
            surf, rect = car.get_rotated_sprite()
            self.screen.blit(surf, rect)

        self._draw_hud(model)
        countdown_text = model.get_countdown_text()
        if countdown_text is not None: 
            self._draw_countdown(countdown_text)
        if model.winner is not None:
            self._draw_winner(model)

        

    def _get_image(self, filename: str) -> pygame.Surface:
        """Renvoie une image de assets/ à la taille d'une case, chargée une seule fois."""
        if filename not in self.images:
            path = os.path.join(ASSETS_DIR, filename)
            img = pygame.image.load(path).convert_alpha()
            self.images[filename] = pygame.transform.smoothscale(
                img, (TILE_SIZE, TILE_SIZE)
            )
        return self.images[filename]

    def _draw_block(self, block, x: int, y: int) -> None:
        """Dessine l'image du bloc sur sa case."""
        self.screen.blit(self._get_image(block.image_name), (x, y))

    def _draw_hud(self, model: GameModel) -> None:
        """Dessine pour chaque joueur son tour, ses checkpoints et l'indicateur DRIFT."""
        if model.circuit is None:
            return

        laps_req = model.circuit.laps_required
        total_cp = len(model.circuit.get_checkpoint_indexes())

        for car in model.cars:
            panel_w, panel_h = 310, 42
            x = 12 if car.player_id == 1 else WINDOW_WIDTH - panel_w - 12
            panel_rect = pygame.Rect(x, 10, panel_w, panel_h)
            pygame.draw.rect(self.screen, COLOR_PANEL, panel_rect, border_radius=8)
            pygame.draw.rect(self.screen, car.color, panel_rect, 2, border_radius=8)

            current_lap = min(car.laps + 1, laps_req)
            info = (
                f"{model.get_player_name(car.player_id)}  |  Tour {current_lap}/{laps_req}  |  "
                f"CP {len(car.checkpoints_passed)}/{total_cp}"
            )
            info_surf = self.hud_font.render(info, True, COLOR_TEXT)
            self.screen.blit(info_surf, (x + 12, panel_rect.centery - info_surf.get_height() // 2))

            if car.is_drifting:
                badge = pygame.Rect(x + panel_w - 66, 18, 56, 26)
                pygame.draw.rect(self.screen, COLOR_ACCENT, badge, border_radius=5)
                drift_surf = self.hud_font.render("DRIFT", True, (20, 20, 30))
                self.screen.blit(drift_surf, drift_surf.get_rect(center=badge.center))

    def _draw_winner(self, model: GameModel) -> None:
        """Dessine l'écran de fin de course avec le nom du gagnant."""
        winner = model.winner
        if winner is None:
            return

        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 130))
        self.screen.blit(overlay, (0, 0))

        cx, cy = WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2
        banner = pygame.Rect(cx - 230, cy - 80, 460, 160)
        pygame.draw.rect(self.screen, COLOR_PANEL, banner, border_radius=12)
        pygame.draw.rect(self.screen, winner.color, banner, 3, border_radius=12)

        win_surf = self.title_font.render(
            f"Victoire de {model.get_player_name(winner.player_id)} !", True, COLOR_ACCENT
        )
        self.screen.blit(win_surf, win_surf.get_rect(center=(cx, cy - 22)))

        sub_surf = self.hud_font.render(
            "Entrée : Rejouer   |   Échap : Menu", True, COLOR_TEXT
        )
        self.screen.blit(sub_surf, sub_surf.get_rect(center=(cx, cy + 32)))



    def _draw_countdown(self, text: str) -> None: 
        """Affiche 3, 2, 1 ou GO en gros au milieu."""
        cx, cy = WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 
        color = (70, 210, 90) if text == "GO !" else COLOR_ACCENT
        # ombre noire decalee pour que ca se lise sur n'importe quel terrain 
        shadow = self.countdown_font.render(text, True, (0, 0, 0))
        self.screen.blit(shadow, shadow.get_rect(center=(cx + 5, cy + 5))) 
        surf = self.countdown_font.render(text, True, color) 
        self.screen.blit(surf, surf.get_rect(center=(cx, cy)))