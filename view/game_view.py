import os
import pygame
from constants import (
    ASSETS_DIR,
    WINDOW_WIDTH, WINDOW_HEIGHT, TILE_SIZE,
    COLOR_BG, COLOR_TEXT, COLOR_TEXT_DIM, COLOR_ACCENT, COLOR_PANEL, COLOR_PANEL_BORDER,
    GameState
)
from model.circuit import CIRCUITS
from model.game_model import GameModel

TILE_IMAGES = {
    "RoadTile": "road.png",
    "GrassTile": "grass.png",
    "DirtTile": "dirt.png",
    "IceTile": "ice.png",
    "VoidTile": "void.png",
}

# Images utilisées pour l'aperçu du circuit dans le menu (lettres des cartes)
PREVIEW_TERRAIN = {"R": "road.png", "G": "grass.png", "D": "dirt.png", "I": "ice.png", "V": "void.png"}
PREVIEW_BLOCKS = {"1": "start.png", "2": "start.png", "L": "finish.png", "B": "boost.png"}
PREVIEW_TILE = 16  # taille d'une case dans l'aperçu


class GameView:

    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.font = pygame.font.SysFont("Arial", 24)
        self.hud_font = pygame.font.SysFont("Arial", 18, bold=True)
        self.title_font = pygame.font.SysFont("Arial", 30, bold=True)
        self.images: dict[str, pygame.Surface] = {}
        self.preview_images: dict[str, pygame.Surface] = {}

    def draw(self, model: GameModel) -> None:
        self.screen.fill(COLOR_BG)
        if model.state == GameState.MENU:
            self._draw_menu(model)
        elif model.state == GameState.RACING:
            self._draw_racing(model)
        pygame.display.flip()

    def _draw_menu(self, model: GameModel) -> None:
        """Affiche le titre, le choix du circuit avec son aperçu et les boutons."""
        cx = WINDOW_WIDTH // 2

        title_surf = self.font.render(
            "Jeu de course 2D", True, COLOR_ACCENT)
        self.screen.blit(title_surf, title_surf.get_rect(center=(cx, 90)))

        self._draw_circuit_preview(model, cx, 130)

        name_surf = self.font.render(
            f"<   {model.get_circuit_name()}   >", True, COLOR_TEXT)
        self.screen.blit(name_surf, name_surf.get_rect(center=(cx, 355)))
        hint_surf = self.hud_font.render(
            "Flèches gauche / droite : changer de circuit", True, COLOR_TEXT_DIM)
        self.screen.blit(hint_surf, hint_surf.get_rect(center=(cx, 390)))

        options = [("JOUER (Enter)", GameState.RACING),
                   ("QUITTER (Escape)", None)]
        for i, (label, _) in enumerate(options):
            y = 470 + i * 80
            rect = pygame.Rect(cx - 140, y - 25, 280, 50)
            pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=8)
            pygame.draw.rect(self.screen, COLOR_PANEL_BORDER,
                             rect, 2, border_radius=8)
            text_surf = self.font.render(
                label, True, COLOR_ACCENT if i == 0 else COLOR_TEXT)
            self.screen.blit(text_surf, text_surf.get_rect(center=rect.center))

    def _draw_circuit_preview(self, model: GameModel, cx: int, top: int) -> None:
        """Dessine en petit le circuit choisi (terrains et blocs), centré en cx."""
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
        """Version réduite d'une image de case, pour l'aperçu du menu."""
        if filename not in self.preview_images:
            self.preview_images[filename] = pygame.transform.smoothscale(
                self._get_image(filename), (PREVIEW_TILE, PREVIEW_TILE)
            )
        return self.preview_images[filename]

    def _draw_racing(self, model: GameModel) -> None:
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
        if model.winner is not None:
            self._draw_winner(model)

    def _get_image(self, filename: str) -> pygame.Surface:
        """Charge et met en cache une image PNG depuis le dossier assets/."""
        if filename not in self.images:
            path = os.path.join(ASSETS_DIR, filename)
            img = pygame.image.load(path).convert_alpha()
            self.images[filename] = pygame.transform.smoothscale(
                img, (TILE_SIZE, TILE_SIZE)
            )
        return self.images[filename]

    def _draw_block(self, block, x: int, y: int) -> None:
        """Dessine l'image associée au bloc sur sa case."""
        self.screen.blit(self._get_image(block.image_name), (x, y))

    def _draw_hud(self, model: GameModel) -> None:
        """Affiche les tours, les checkpoints validés et l'état de dérapage des joueurs."""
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
                f"J{car.player_id}  |  Tour {current_lap}/{laps_req}  |  "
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
        """Affiche l'écran de fin de course avec le joueur gagnant."""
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
            f"Victoire du Joueur {winner.player_id} !", True, COLOR_ACCENT
        )
        self.screen.blit(win_surf, win_surf.get_rect(center=(cx, cy - 22)))

        sub_surf = self.hud_font.render(
            "Entrée : Rejouer   |   Échap : Menu", True, COLOR_TEXT
        )
        self.screen.blit(sub_surf, sub_surf.get_rect(center=(cx, cy + 32)))
            
        
