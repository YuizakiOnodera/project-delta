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
from src.states.title import TitleState
from src.states.overworld import OverworldState
from src.states.battle import BattleState
from src.save_manager import load_game


class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Project Delta - Indtech Resistance")
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.canvas = pygame.Surface((NATIVE_WIDTH, NATIVE_HEIGHT))
        self.clock = pygame.time.Clock()
        self.running = True

        self.player: Player | None = None
        self.overworld: OverworldState | None = None
        self.state = TitleState(self.start_new_game, self.continue_game)

    def start_new_game(self):
        self.player = Player(2 * TILE_SIZE + 2, 2 * TILE_SIZE + 2)
        self.overworld = OverworldState(
            self.player, self.start_battle, self.return_to_title
        )
        self.state = self.overworld

    def continue_game(self):
        save_data = load_game()
        if not save_data:
            self.start_new_game()
            return

        p_data = save_data["player"]
        pos_x, pos_y = p_data["pos"]
        self.player = Player(pos_x, pos_y)
        self.player.facing = p_data.get("facing", "down")
        self.player.level = p_data.get("level", 1)
        self.player.max_hp = p_data.get("max_hp", 60)
        self.player.hp = p_data.get("hp", 60)
        self.player.max_mp = p_data.get("max_mp", 20)
        self.player.mp = p_data.get("mp", 20)
        self.player.base_atk = p_data.get("base_atk", 10)
        self.player.base_def = p_data.get("base_def", 4)
        self.player.exp = p_data.get("exp", 0)
        self.player.next_exp = p_data.get("next_exp", 30)
        self.player.weapon_name = p_data.get("weapon_name", "Pipa Besi")
        self.player.weapon_atk = p_data.get("weapon_atk", 0)
        self.player.inventory = p_data.get("inventory", ["nano_patch"])

        self.overworld = OverworldState(
            self.player,
            self.start_battle,
            self.return_to_title,
            world_state=save_data.get("world"),
        )
        self.state = self.overworld
        self.overworld.dialogue_box.start(
            "Sistem", ["Data penyimpanan berhasil dimuat!"]
        )

    def return_to_title(self):
        self.state = TitleState(self.start_new_game, self.continue_game)

    def start_battle(self, enemy_id: str):
        self.state = BattleState(self.player, enemy_id, self.end_battle)

    def end_battle(self, victory: bool, is_boss: bool):
        self.state = self.overworld
        if victory and is_boss:
            self.overworld.remove_boss()
            self.overworld.save_current_progress()
            self.overworld.dialogue_box.start(
                "Prolog Selesai!",
                [
                    "Commander Lickers berhasil dikalahkan! Gerbang perbatasan Indtech terbuka.",
                    "Progres otomatis tersimpan. Perjalanan melawan rezim Wowox baru saja dimulai...",
                ],
            )
        elif not victory:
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