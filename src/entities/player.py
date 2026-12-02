import pygame
from src.settings import COLORS


class Player:
    def get_interact_rect(self) -> pygame.Rect:
        offsets = {
            "down": (0, 12),
            "up": (0, -10),
            "left": (-10, 0),
            "right": (12, 0),
        }
        ox, oy = offsets[self.facing]
        return pygame.Rect(self.rect.x + ox, self.rect.y + oy, 10, 10)
    
    def __init__(self, x: float, y: float):
        self.pos = pygame.math.Vector2(x, y)
        # Hitbox 12x12 (lebih kecil dari tile 16x16 agar mudah melewati lorong sempit)
        self.rect = pygame.Rect(round(x), round(y), 12, 12)
        self.speed = 75.0  # Pixel per detik pada resolusi native
        self.facing = "down"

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

    def update(self, dt: float, obstacles: list[pygame.Rect]):
        direction = self.handle_input()

        # Gerak & cek collision sumbu X
        self.pos.x += direction.x * self.speed * dt
        self.rect.x = round(self.pos.x)
        for wall in obstacles:
            if self.rect.colliderect(wall):
                if direction.x > 0:
                    self.rect.right = wall.left
                elif direction.x < 0:
                    self.rect.left = wall.right
                self.pos.x = self.rect.x

        # Gerak & cek collision sumbu Y
        self.pos.y += direction.y * self.speed * dt
        self.rect.y = round(self.pos.y)
        for wall in obstacles:
            if self.rect.colliderect(wall):
                if direction.y > 0:
                    self.rect.bottom = wall.top
                elif direction.y < 0:
                    self.rect.top = wall.bottom
                self.pos.y = self.rect.y

    def draw(self, surface: pygame.Surface):
        pygame.draw.rect(surface, COLORS["player"], self.rect)
        pygame.draw.rect(surface, COLORS["player_border"], self.rect, 1)

        # Indikator mata sesuai arah hadap karakter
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