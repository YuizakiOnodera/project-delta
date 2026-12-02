import json
import random
from pathlib import Path
import pygame
from src.settings import TILE_SIZE, COLORS
from src.entities.player import Player
from src.entities.npc import MapEntity
from src.ui.dialogue_box import DialogueBox
from src.ui.field_menu import FieldMenu
from src.save_manager import save_game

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
    def __init__(
        self,
        player: Player,
        on_start_battle,
        on_return_title,
        world_state: dict | None = None,
    ):
        self.player = player
        self.on_start_battle = on_start_battle
        self.dialogues = self._load_json("data/dialogues.json")
        self.items_data = self._load_json("data/items.json")
        self.dialogue_box = DialogueBox()
        self.hud_font = pygame.font.Font("assets/fonts/PressStart2P-Regular.ttf", 8)

        self.opened_chests: set[tuple[int, int]] = set()
        self.boss_defeated = False
        self.encounter_timer = 0.0

        self.entities = [
            MapEntity(4, 2, (52, 199, 145), "npc_intel", is_boss=False),
            MapEntity(17, 12, (214, 54, 68), "boss_lickers", is_boss=True),
        ]

        if world_state:
            self.opened_chests = {
                tuple(coord) for coord in world_state.get("opened_chests", [])
            }
            if world_state.get("boss_defeated", False):
                self.boss_defeated = True
                self.entities = [e for e in self.entities if not e.is_boss]

        self.field_menu = FieldMenu(
            self.player, self.items_data, self.save_current_progress, on_return_title
        )

        self.obstacles: list[pygame.Rect] = []
        self.chest_rects: dict[tuple[int, int], pygame.Rect] = {}
        self._build_collisions()

    def _load_json(self, relative_path: str) -> dict:
        with Path(relative_path).open("r", encoding="utf-8") as f:
            return json.load(f)

    def save_current_progress(self):
        save_game(self.player, self.opened_chests, self.boss_defeated)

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

    def trigger_dialogue(self, key: str, on_complete=None):
        data = self.dialogues[key]
        self.dialogue_box.start(data["speaker"], data["lines"], on_complete)

    def remove_boss(self):
        self.boss_defeated = True
        self.entities = [e for e in self.entities if not e.is_boss]
        self._build_collisions()

    def _interact(self):
        interact_zone = self.player.get_interact_rect()

        for entity in self.entities:
            if interact_zone.colliderect(entity.rect):
                if entity.is_boss:
                    self.trigger_dialogue(
                        entity.dialogue_key,
                        on_complete=lambda: self.on_start_battle("lickers"),
                    )
                else:
                    self.trigger_dialogue(entity.dialogue_key)
                return

        for coord, rect in self.chest_rects.items():
            if interact_zone.colliderect(rect):
                if coord in self.opened_chests:
                    self.trigger_dialogue("chest_empty")
                else:
                    self.opened_chests.add(coord)
                    if coord == (6, 6):
                        self.player.add_item("vibro_keris", self.items_data["vibro_keris"])
                        self.player.add_item("nano_patch", self.items_data["nano_patch"])
                        self.player.add_item("nano_patch", self.items_data["nano_patch"])
                        self.trigger_dialogue("chest_weapon")
                    else:
                        self.player.add_item("nano_patch", self.items_data["nano_patch"])
                        self.trigger_dialogue("chest_supply")
                return

    def handle_event(self, event: pygame.event.Event):
        if self.field_menu.active:
            self.field_menu.handle_event(event)
            return

        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_ESCAPE, pygame.K_TAB) and not self.dialogue_box.active:
                self.field_menu.open()
            elif event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_z):
                if self.dialogue_box.active:
                    self.dialogue_box.advance()
                else:
                    self._interact()

    def update(self, dt: float):
        if self.field_menu.active:
            return

        if self.dialogue_box.active:
            self.dialogue_box.update(dt)
            return

        moved = self.player.update(dt, self.obstacles)
        if moved:
            tile_x = self.player.rect.centerx // TILE_SIZE
            tile_y = self.player.rect.centery // TILE_SIZE
            if WORLD_MAP[tile_y][tile_x] == 0:
                self.encounter_timer += dt
                if self.encounter_timer >= 2.8:
                    self.encounter_timer = 0.0
                    if random.random() < 0.45:
                        enemy = "bazer" if random.random() < 0.7 else "terwok"
                        self.on_start_battle(enemy)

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

        # Indikator kecil tombol menu di pojok kiri atas
        if not self.dialogue_box.active and not self.field_menu.active:
            badge_rect = pygame.Rect(4, 4, 88, 13)
            pygame.draw.rect(surface, (16, 20, 30), badge_rect)
            pygame.draw.rect(surface, (180, 190, 210), badge_rect, 1)
            badge_txt = self.hud_font.render("[ESC] Menu", False, (235, 240, 245))
            surface.blit(badge_txt, (8, 7))

        self.dialogue_box.draw(surface)
        self.field_menu.draw(surface)