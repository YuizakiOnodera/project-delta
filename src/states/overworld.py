import json
from pathlib import Path
import pygame
from src.settings import TILE_SIZE, COLORS
from src.entities.player import Player
from src.entities.npc import MapEntity
from src.ui.dialogue_box import DialogueBox

# 0: Rumput | 1: Reruntuhan/Pohon | 2: Jalan Beton | 3: Peti Suplai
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
    def __init__(self, on_start_battle=None):
        self.on_start_battle = on_start_battle
        self.dialogues = self._load_json("data/dialogues.json")
        self.dialogue_box = DialogueBox()
        self.opened_chests: set[tuple[int, int]] = set()
        self.inventory: list[str] = []

        self.player = Player(2 * TILE_SIZE + 2, 2 * TILE_SIZE + 2)
        self.entities = [
            MapEntity(4, 2, (52, 199, 145), "npc_intel", is_boss=False),
            MapEntity(17, 12, (214, 54, 68), "boss_lickers", is_boss=True),
        ]

        self.obstacles: list[pygame.Rect] = []
        self.chest_rects: dict[tuple[int, int], pygame.Rect] = {}
        self._build_collisions()

    def _load_json(self, relative_path: str) -> dict:
        path = Path(relative_path)
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)

    def _build_collisions(self):
        self.obstacles.clear()
        self.chest_rects.clear()
        for row_idx, row in enumerate(WORLD_MAP):
            for col_idx, tile in enumerate(row):
                if tile in (1, 3):
                    rect = pygame.Rect(
                        col_idx * TILE_SIZE, row_idx * TILE_SIZE, TILE_SIZE, TILE_SIZE
                    )
                    self.obstacles.append(rect)
                    if tile == 3:
                        self.chest_rects[(col_idx, row_idx)] = rect

        for entity in self.entities:
            self.obstacles.append(entity.rect)

    def _trigger_dialogue(self, key: str, on_complete=None):
        data = self.dialogues[key]
        self.dialogue_box.start(data["speaker"], data["lines"], on_complete)

    def _interact(self):
        interact_zone = self.player.get_interact_rect()

        # 1. Cek interaksi dengan NPC atau Mini-Boss
        for entity in self.entities:
            if interact_zone.colliderect(entity.rect):
                if entity.is_boss:
                    self._trigger_dialogue(
                        entity.dialogue_key,
                        on_complete=lambda: self._trigger_boss_battle("lickers"),
                    )
                else:
                    self._trigger_dialogue(entity.dialogue_key)
                return

        # 2. Cek interaksi dengan Peti Harta
        for coord, rect in self.chest_rects.items():
            if interact_zone.colliderect(rect):
                if coord in self.opened_chests:
                    self._trigger_dialogue("chest_empty")
                else:
                    self.opened_chests.add(coord)
                    if coord == (6, 6):
                        self.inventory.extend(["vibro_keris", "nano_patch", "nano_patch"])
                        self._trigger_dialogue("chest_weapon")
                    else:
                        self.inventory.append("nano_patch")
                        self._trigger_dialogue("chest_supply")
                return

    def _trigger_boss_battle(self, enemy_id: str):
        if self.on_start_battle:
            self.on_start_battle(enemy_id)
        else:
            print(f"[EVENT] Pertarungan dimulai melawan: {enemy_id}! Inventory: {self.inventory}")

    def handle_event(self, event: pygame.event.Event):
        if event.type == pygame.KEYDOWN and event.key in (
            pygame.K_SPACE,
            pygame.K_RETURN,
            pygame.K_z,
        ):
            if self.dialogue_box.active:
                self.dialogue_box.advance()
            else:
                self._interact()

    def update(self, dt: float):
        if self.dialogue_box.active:
            self.dialogue_box.update(dt)
            return  # Kunci pergerakan pemain saat dialog terbuka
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
                    is_open = (col_idx, row_idx) in self.opened_chests
                    chest_color = (110, 95, 75) if is_open else COLORS["chest"]
                    pygame.draw.rect(surface, chest_color, chest_rect)
                    pygame.draw.rect(surface, (45, 30, 15), chest_rect, 1)

        for entity in self.entities:
            entity.draw(surface)

        self.player.draw(surface)
        self.dialogue_box.draw(surface)