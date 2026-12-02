import pygame
from src.settings import TILE_SIZE


class MapEntity:
    def __init__(
        self,
        tile_x: int,
        tile_y: int,
        color: tuple[int, int, int],
        dialogue_key: str,
        is_boss: bool = False,
    ):
        self.tile_pos = (tile_x, tile_y)
        self.rect = pygame.Rect(
            tile_x * TILE_SIZE + 2, tile_y * TILE_SIZE + 2, 12, 12
        )
        self.color = color
        self.dialogue_key = dialogue_key
        self.is_boss = is_boss

    def draw(self, surface: pygame.Surface):
        pygame.draw.rect(surface, self.color, self.rect)
        border = (255, 215, 0) if self.is_boss else (20, 25, 35)
        pygame.draw.rect(surface, border, self.rect, 1)
        # Mata karakter NPC/Boss
        pygame.draw.rect(
            surface, (255, 255, 255), (self.rect.x + 3, self.rect.y + 4, 2, 2)
        )
        pygame.draw.rect(
            surface, (255, 255, 255), (self.rect.x + 7, self.rect.y + 4, 2, 2)
        )