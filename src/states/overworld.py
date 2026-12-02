import pygame
from src.settings import TILE_SIZE, COLORS
from src.entities.player import Player

# 0: Rumput | 1: Pohon/Tembok | 2: Jalan Setapak | 3: Peti Harta
WORLD_MAP = [
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
    [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 3, 1],
    [1, 0, 0, 0, 0, 1, 0, 0, 2, 2, 2, 0, 1, 0, 0, 1, 1, 0, 0, 1],
    [1, 0, 0, 2, 2, 2, 2, 2, 2, 0, 2, 0, 0, 0, 0, 1, 0, 0, 0, 1],
    [1, 0, 0, 2, 0, 0, 0, 0, 0, 0, 2, 2, 2, 2, 0, 0, 0, 0, 0, 1],
    [1, 1, 0, 2, 0, 1, 1, 1, 0, 0, 0, 0, 0, 2, 0, 0, 1, 1, 1, 1],
    [1, 0, 0, 2, 0, 1, 3, 1, 0, 0, 0, 0, 0, 2, 0, 0, 0, 0, 0, 1],
    [1, 0, 0, 2, 2, 2, 0, 2, 2, 2, 2, 0, 0, 2, 2, 2, 2, 0, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 0, 0, 0, 0, 0, 2, 0, 0, 1],
    [1, 0, 1, 1, 0, 0, 1, 1, 1, 0, 2, 0, 1, 1, 0, 0, 2, 0, 0, 1],
    [1, 0, 1, 0, 0, 0, 0, 0, 1, 0, 2, 2, 2, 1, 0, 0, 2, 2, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 0, 0, 0, 0, 2, 0, 1],
    [1, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 2, 2, 2, 2, 2, 2, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
]


class OverworldState:
    def __init__(self):
        self.obstacles: list[pygame.Rect] = []
        self._build_collisions()
        # Spawn pemain di koordinat tile (2, 2)
        self.player = Player(2 * TILE_SIZE + 2, 2 * TILE_SIZE + 2)

    def _build_collisions(self):
        self.obstacles.clear()
        for row_idx, row in enumerate(WORLD_MAP):
            for col_idx, tile in enumerate(row):
                if tile in (1, 3):  # Tembok dan peti bersifat padat
                    rect = pygame.Rect(
                        col_idx * TILE_SIZE, row_idx * TILE_SIZE, TILE_SIZE, TILE_SIZE
                    )
                    self.obstacles.append(rect)

    def handle_event(self, event: pygame.event.Event):
        pass  # Siap dipakai untuk tombol interaksi (Z / Enter / Space) di Tahap 2

    def update(self, dt: float):
        self.player.update(dt, self.obstacles)

    def draw(self, surface: pygame.Surface):
        for row_idx, row in enumerate(WORLD_MAP):
            for col_idx, tile in enumerate(row):
                rect = pygame.Rect(
                    col_idx * TILE_SIZE, row_idx * TILE_SIZE, TILE_SIZE, TILE_SIZE
                )
                if tile == 0:
                    pygame.draw.rect(surface, COLORS["grass"], rect)
                    pygame.draw.rect(
                        surface, COLORS["grass_detail"], (rect.x + 4, rect.y + 6, 2, 2)
                    )
                elif tile == 2:
                    pygame.draw.rect(surface, COLORS["path"], rect)
                elif tile == 1:
                    pygame.draw.rect(surface, COLORS["wall"], rect)
                    pygame.draw.rect(
                        surface, COLORS["wall_top"], (rect.x + 2, rect.y + 2, 12, 10)
                    )
                elif tile == 3:
                    pygame.draw.rect(surface, COLORS["grass"], rect)
                    chest_rect = pygame.Rect(rect.x + 3, rect.y + 4, 10, 9)
                    pygame.draw.rect(surface, COLORS["chest"], chest_rect)
                    pygame.draw.rect(surface, (60, 35, 10), chest_rect, 1)

        self.player.draw(surface)