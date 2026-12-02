import pygame
from src.settings import COLORS


class Player:
    def __init__(self, x: float, y: float):
        self.pos = pygame.math.Vector2(x, y)
        self.rect = pygame.Rect(round(x), round(y), 12, 12)
        self.speed = 75.0
        self.facing = "down"

        # Stat RPG Karakter Utama (Pejuang Indtech)
        self.name = "Delta-01"
        self.level = 1
        self.max_hp = 60
        self.hp = 60
        self.max_mp = 20
        self.mp = 20
        self.base_atk = 10
        self.base_def = 4
        self.exp = 0
        self.next_exp = 30

        # Equipment & Inventory
        self.weapon_name = "Pipa Besi"
        self.weapon_atk = 0
        self.inventory: list[str] = ["nano_patch"]

    def get_total_atk(self) -> int:
        atk = self.base_atk + self.weapon_atk
        # Pasif Mental Baja WNI: +50% ATK saat HP <= 30%
        if self.hp <= int(self.max_hp * 0.3):
            atk = int(atk * 1.5)
        return atk

    def is_tekad_baja_active(self) -> bool:
        return self.hp <= int(self.max_hp * 0.3)

    def add_item(self, item_id: str, item_data: dict):
        if item_data.get("type") == "weapon":
            self.weapon_name = item_data["name"]
            self.weapon_atk = item_data["bonus_atk"]
        else:
            self.inventory.append(item_id)

    def gain_exp(self, amount: int) -> bool:
        self.exp += amount
        leveled_up = False
        while self.exp >= self.next_exp:
            self.exp -= self.next_exp
            self.level += 1
            self.next_exp = int(self.next_exp * 1.5)
            self.max_hp += 15
            self.max_mp += 5
            self.base_atk += 3
            self.base_def += 1
            self.hp = self.max_hp
            self.mp = self.max_mp
            leveled_up = True
        return leveled_up

    def handle_input(self) -> pygame.math.Vector2:
        keys = pygame.key.get_pressed()
        direction = pygame.math.Vector2(0, 0)

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            direction.x -= 1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            direction.x += 1
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            direction.y -= 1
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            direction.y += 1

        if direction.length() > 0:
            direction = direction.normalize()
            if abs(direction.x) > abs(direction.y):
                self.facing = "right" if direction.x > 0 else "left"
            else:
                self.facing = "down" if direction.y > 0 else "up"

        return direction

    def update(self, dt: float, obstacles: list[pygame.Rect]) -> bool:
        direction = self.handle_input()
        moved = direction.length() > 0

        self.pos.x += direction.x * self.speed * dt
        self.rect.x = round(self.pos.x)
        for wall in obstacles:
            if self.rect.colliderect(wall):
                if direction.x > 0:
                    self.rect.right = wall.left
                elif direction.x < 0:
                    self.rect.left = wall.right
                self.pos.x = self.rect.x

        self.pos.y += direction.y * self.speed * dt
        self.rect.y = round(self.pos.y)
        for wall in obstacles:
            if self.rect.colliderect(wall):
                if direction.y > 0:
                    self.rect.bottom = wall.top
                elif direction.y < 0:
                    self.rect.top = wall.bottom
                self.pos.y = self.rect.y

        return moved

    def get_interact_rect(self) -> pygame.Rect:
        offsets = {
            "down": (0, 12),
            "up": (0, -10),
            "left": (-10, 0),
            "right": (12, 0),
        }
        ox, oy = offsets[self.facing]
        return pygame.Rect(self.rect.x + ox, self.rect.y + oy, 10, 10)

    def draw(self, surface: pygame.Surface):
        pygame.draw.rect(surface, COLORS["player"], self.rect)
        pygame.draw.rect(surface, COLORS["player_border"], self.rect, 1)

        eye_offsets = {
            "down": [(3, 7), (7, 7)],
            "up": [(3, 2), (7, 2)],
            "left": [(2, 4), (2, 7)],
            "right": [(8, 4), (8, 7)],
        }
        for ox, oy in eye_offsets[self.facing]:
            pygame.draw.rect(
                surface, COLORS["eye"], (self.rect.x + ox, self.rect.y + oy, 2, 2)
            )