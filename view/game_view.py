import pygame
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, TILE_SIZE,
    COLOR_BG, COLOR_TEXT, COLOR_ACCENT, COLOR_PANEL, COLOR_PANEL_BORDER,
    COLOR_HUD_MISSING, GameState
)
from model.block import FinishLineBlock
from model.game_model import GameModel


class GameView:

    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.font = pygame.font.SysFont("Arial", 24)
        self.hud_font = pygame.font.SysFont("Arial", 18, bold=True)
        self.title_font = pygame.font.SysFont("Arial", 30, bold=True)

    def draw(self, model: GameModel) -> None:
        self.screen.fill(COLOR_BG)
        if model.state == GameState.MENU:
            self._draw_menu(model)
        elif model.state == GameState.RACING:
            self._draw_racing(model)
        pygame.display.flip()

    def _draw_menu(self, model: GameModel) -> None:
        cx = WINDOW_WIDTH // 2

        title_surf = self.font.render(
            "Jeu de course 2D", True, COLOR_ACCENT)
        self.screen.blit(title_surf, title_surf.get_rect(center=(cx, 160)))

        options = [("JOUER (Enter)", GameState.RACING),
                   ("QUITTER (Escape)", None)]
        for i, (label, _) in enumerate(options):
            y = 320 + i * 80
            rect = pygame.Rect(cx - 140, y - 25, 280, 50)
            pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=8)
            pygame.draw.rect(self.screen, COLOR_PANEL_BORDER,
                             rect, 2, border_radius=8)
            text_surf = self.font.render(
                label, True, COLOR_ACCENT if i == 0 else COLOR_TEXT)
            self.screen.blit(text_surf, text_surf.get_rect(center=rect.center))

    def _draw_racing(self, model: GameModel) -> None:
        if model.circuit is None:
            return

        for row_idx, row in enumerate(model.circuit.grid):
            for col_idx, tile in enumerate(row):
                x, y = col_idx * TILE_SIZE, row_idx * TILE_SIZE
                self.screen.blit(tile.get_sprite(TILE_SIZE), (x, y))
                if tile.block is not None:
                    self._draw_block(tile.block, x, y)

        for car in model.cars:
            surf, rect = car.get_rotated_sprite()
            self.screen.blit(surf, rect)
        
        self._draw_hud(model)
        if model.winner is not None:
            self._draw_winner(model)

    def _draw_block(self, block, x: int, y: int) -> None:
        """Dessine un bloc : un carré de couleur avec sa lettre."""
        if isinstance(block, FinishLineBlock):
            self._draw_finish_line(x, y)
            return
        rect = pygame.Rect(x + 4, y + 4, TILE_SIZE - 8, TILE_SIZE - 8)
        pygame.draw.rect(self.screen, block.color, rect, border_radius=6)
        text = self.font.render(block.label, True, COLOR_TEXT)
        self.screen.blit(text, text.get_rect(center=rect.center))

    def _draw_finish_line(self, x: int, y: int) -> None:
        """Dessine la ligne d'arrivée en damier noir et blanc."""
        size = TILE_SIZE // 4
        for i in range(4):
            for j in range(4):
                color = (240, 240, 240) if (i + j) % 2 == 0 else (20, 20, 20)
                pygame.draw.rect(self.screen, color, (x + i * size, y + j * size, size, size))

            
    def _draw_hud(self, model: GameModel) -> None:
        """Affiche les tours, les checkpoints validés et l'état de dérapage des joueurs."""
        if model.circuit is None:
            return

        laps_req = model.circuit.laps_required
        checkpoints = model.circuit.get_checkpoint_indexes()

        for car in model.cars:
            panel_w, panel_h = 310, 42
            x = 12 if car.player_id == 1 else WINDOW_WIDTH - panel_w - 12
            panel_rect = pygame.Rect(x, 10, panel_w, panel_h)
            pygame.draw.rect(self.screen, COLOR_PANEL, panel_rect, border_radius=8)
            pygame.draw.rect(self.screen, car.color, panel_rect, 2, border_radius=8)

            current_lap = min(car.laps + 1, laps_req)
            info = f"J{car.player_id}  |  Tour {current_lap}/{laps_req}  |  "
            text_x = self._draw_hud_text(info, x + 12, panel_rect.centery, COLOR_TEXT)
            # checkpoints passés en couleur du joueur, ceux qui manquent en gris
            for index in checkpoints:
                color = car.color if index in car.checkpoints_passed else COLOR_HUD_MISSING
                text_x = self._draw_hud_text(f"C{index} ", text_x, panel_rect.centery, color)

            if car.is_drifting:
                badge = pygame.Rect(x + panel_w - 66, 18, 56, 26)
                pygame.draw.rect(self.screen, COLOR_ACCENT, badge, border_radius=5)
                drift_surf = self.hud_font.render("DRIFT", True, (20, 20, 30))
                self.screen.blit(drift_surf, drift_surf.get_rect(center=badge.center))

    def _draw_hud_text(self, text: str, x: int, center_y: int, color: tuple[int, int, int]) -> int:
        """Écrit un texte dans le HUD et renvoie la position x juste après."""
        surf = self.hud_font.render(text, True, color)
        self.screen.blit(surf, (x, center_y - surf.get_height() // 2))
        return x + surf.get_width()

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
            
