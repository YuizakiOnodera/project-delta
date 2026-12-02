import sys
import pygame
from src.settings import (
    NATIVE_WIDTH,
    NATIVE_HEIGHT,
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    FPS,
    TILE_SIZE,
)
from src.entities.player import Player
from src.states.overworld import OverworldState
from src.states.battle import BattleState


class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Project Delta - Indtech Resistance")
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.canvas = pygame.Surface((NATIVE_WIDTH, NATIVE_HEIGHT))
        self.clock = pygame.time.Clock()
        self.running = True

        self.player = Player(2 * TILE_SIZE + 2, 2 * TILE_SIZE + 2)
        self.overworld = OverworldState(self.player, self.start_battle)
        self.state = self.overworld

    def start_battle(self, enemy_id: str):
        self.state = BattleState(self.player, enemy_id, self.end_battle)

    def end_battle(self, victory: bool, is_boss: bool):
        self.state = self.overworld
        if victory and is_boss:
            self.overworld.remove_boss()
            self.overworld.dialogue_box.start(
                "Prolog Selesai!",
                [
                    "Commander Lickers berhasil dikalahkan! Gerbang perbatasan Indtech terbuka.",
                    "Perjalanan membebaskan dunia dari rezim Wowox baru saja dimulai...",
                ],
            )
        elif not victory:
            # Respawn di titik awal Indtech dengan HP & MP penuh
            self.player.pos.update(2 * TILE_SIZE + 2, 2 * TILE_SIZE + 2)
            self.player.rect.topleft = (round(self.player.pos.x), round(self.player.pos.y))
            self.player.hp = self.player.max_hp
            self.player.mp = self.player.max_mp
            self.overworld.dialogue_box.start(
                "Agen Raka (Intel Indtech)",
                ["Kami berhasil menarikmu mundur dari zona bahaya. Pulihkan tenagamu dulu!"],
            )

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                self.state.handle_event(event)

            self.state.update(dt)
            self.state.draw(self.canvas)

            scaled_surface = pygame.transform.scale(
                self.canvas, (WINDOW_WIDTH, WINDOW_HEIGHT)
            )
            self.screen.blit(scaled_surface, (0, 0))
            pygame.display.flip()

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    Game().run()