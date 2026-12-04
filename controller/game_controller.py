import pygame
import sys
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, FPS, MAX_NAME_LENGTH,
    GameState
)
from model.game_model import GameModel
from view.game_view import GameView
from controller.input_handler import InputHandler


class GameController:
    """Fait le lien entre le clavier/la souris, le modèle et la vue."""

    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()
        self.model = GameModel()
        self.view = GameView(self.screen)
        self.input_handler = InputHandler()
        self.running = True

    def run(self) -> None:
        """Boucle principale : événements, mise à jour, affichage."""
        while self.running:
            self.handle_events()
            self.update()
            self.render()
            self.clock.tick(FPS)

    def handle_events(self) -> None:
        """Traite les événements pygame (fermeture, touches, clics)."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit()

            elif event.type == pygame.KEYDOWN:
                self.handle_keydown(event)

            elif event.type == pygame.MOUSEBUTTONDOWN and self.model.state == GameState.MENU:
                self.handle_menu_click(event.pos)

    def handle_keydown(self, event: pygame.event.Event) -> None:
        """Envoie la touche au bon traitement selon l'état du jeu."""
        state = self.model.state

        if state == GameState.MENU:
            if self.model.input != 0:
                self.handle_name_typing(event)
            else:
                self.handle_menu_key(event.key)
        elif state == GameState.RACING:
            self.handle_racing_key(event.key)

    def handle_name_typing(self, event: pygame.event.Event) -> None:
        """Ajoute ou efface des lettres dans le nom du joueur sélectionné."""
        name = self.model.player1_name if self.model.input == 1 else self.model.player2_name

        if event.key in (pygame.K_RETURN, pygame.K_ESCAPE):
            self.model.input = 0  # fin de la saisie
            return
        if event.key == pygame.K_BACKSPACE:
            name = name[:-1]  # efface la dernière lettre
        elif event.unicode.isprintable() and len(name) < MAX_NAME_LENGTH:
            name += event.unicode

        if self.model.input == 1:
            self.model.player1_name = name
        else:
            self.model.player2_name = name

    def handle_menu_click(self, pos: tuple[int, int]) -> None:
        """Réagit à un clic sur un des boutons du menu."""
        button = self.view.get_menu_button_at(pos)
        self.model.input = 0  # un clic ailleurs arrête la saisie

        if button == "name_1":
            self.model.input = 1
        elif button == "name_2":
            self.model.input = 2
        elif button == "circuit_prev":
            self.model.change_circuit(-1)
        elif button == "circuit_next":
            self.model.change_circuit(1)
        elif button == "car_1_prev":
            self.model.change_car(1, -1)
        elif button == "car_1_next":
            self.model.change_car(1, 1)
        elif button == "car_2_prev":
            self.model.change_car(2, -1)
        elif button == "car_2_next":
            self.model.change_car(2, 1)
        elif button == "start":
            self.start_race()
        elif button == "quit":
            self.quit()

    def handle_menu_key(self, key: int) -> None:
        """Gère les touches du menu : lancer, quitter, changer de circuit."""
        if key == pygame.K_RETURN:
            self.start_race()
        elif key == pygame.K_ESCAPE:
            self.quit()
        elif key == pygame.K_LEFT:
            self.model.change_circuit(-1)
        elif key == pygame.K_RIGHT:
            self.model.change_circuit(1)

    def start_race(self) -> None:
        """Charge le circuit choisi et lance la course."""
        self.model.load_circuit()
        self.model.state = GameState.RACING

    def handle_racing_key(self, key: int) -> None:
        """Revient au menu (Échap) ou relance la course une fois finie (Entrée)."""
        if key == pygame.K_ESCAPE:
            self.model.state = GameState.MENU
        elif key == pygame.K_RETURN and self.model.winner is not None:
            self.model.load_circuit()

    def update(self) -> None:
        """Applique les commandes des joueurs puis fait avancer la course."""
        if self.model.state != GameState.RACING or self.model.winner is not None:
            return
        if not self.model.is_countdown():
            for car in self.model.cars:
                player_input = self.input_handler.get_inputs(car.player_id)
                self.apply_input(car, player_input)
        self.model.update()

    def apply_input(self, car, player_input) -> None:
        """Transmet à la voiture les actions demandées par son joueur."""
        if player_input["accelerate"]:
            car.accelerate()
        if player_input["brake"]:
            car.brake_or_reverse()
        if player_input["left"]:
            car.turn_left()
        if player_input["right"]:
            car.turn_right()

    def render(self) -> None:
        """Demande à la vue de dessiner l'état actuel."""
        self.view.draw(self.model)

    def quit(self) -> None:
        """Ferme le jeu."""
        self.running = False
        pygame.quit()
        sys.exit()
