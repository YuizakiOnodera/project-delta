import sys
import pygame
from src.settings import NATIVE_WIDTH, NATIVE_HEIGHT, WINDOW_WIDTH, WINDOW_HEIGHT, FPS
from src.states.overworld import OverworldState


class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Project-Delta")
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.canvas = pygame.Surface((NATIVE_WIDTH, NATIVE_HEIGHT))
        self.clock = pygame.time.Clock()
        self.running = True

        # State Machine aktif
        self.state = OverworldState()

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                self.state.handle_event(event)

            self.state.update(dt)
            self.state.draw(self.canvas)

            # Scale canvas pixel ke ukuran window tanpa blur
            scaled_surface = pygame.transform.scale(
                self.canvas, (WINDOW_WIDTH, WINDOW_HEIGHT)
            )
            self.screen.blit(scaled_surface, (0, 0))
            pygame.display.flip()

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    Game().run()