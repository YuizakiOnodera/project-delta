import pygame
from src.settings import NATIVE_WIDTH, NATIVE_HEIGHT
from src.entities.player import Player


class FieldMenu:
    def __init__(self, player: Player, items_data: dict, on_save, on_title):
        self.player = player
        self.items_data = items_data
        self.on_save = on_save
        self.on_title = on_title

        self.active = False
        self.options = ["Save Game", "Use Patch", "Title", "Resume"]
        self.selected_idx = 0
        self.feedback = ""
        self.font = pygame.font.Font("assets/fonts/PressStart2P-Regular.ttf", 8)

    def open(self):
        self.active = True
        self.selected_idx = 0
        self.feedback = ""

    def close(self):
        self.active = False
        self.feedback = ""

    def handle_event(self, event: pygame.event.Event):
        if not self.active or event.type != pygame.KEYDOWN:
            return

        if event.key in (pygame.K_ESCAPE, pygame.K_TAB, pygame.K_x):
            self.close()
        elif event.key in (pygame.K_UP, pygame.K_w):
            self.selected_idx = (self.selected_idx - 1) % len(self.options)
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            self.selected_idx = (self.selected_idx + 1) % len(self.options)
        elif event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_z):
            choice = self.options[self.selected_idx]
            if choice == "Save Game":
                self.on_save()
                self.feedback = "Progres tersimpan!"
            elif choice == "Use Patch":
                self._use_nano_patch()
            elif choice == "Title":
                self.close()
                self.on_title()
            elif choice == "Resume":
                self.close()

    def _use_nano_patch(self):
        if "nano_patch" not in self.player.inventory:
            self.feedback = "Stok Nano-Patch habis!"
            return
        if self.player.hp >= self.player.max_hp:
            self.feedback = "HP sudah penuh!"
            return

        self.player.inventory.remove("nano_patch")
        heal = self.items_data["nano_patch"]["heal_hp"]
        self.player.hp = min(self.player.max_hp, self.player.hp + heal)
        self.feedback = f"Pulih +{heal} HP!"

    def draw(self, surface: pygame.Surface):
        if not self.active:
            return

        box = pygame.Rect(16, 24, NATIVE_WIDTH - 32, NATIVE_HEIGHT - 48)
        pygame.draw.rect(surface, (16, 20, 30), box)
        pygame.draw.rect(surface, (220, 225, 235), box, 1)

        # Garis pemisah kolom Status (kiri) dan Menu (kanan)
        pygame.draw.line(surface, (90, 100, 120), (194, 32), (194, 178), 1)

        # Kolom Kiri: Status Karakter
        potions = self.player.inventory.count("nano_patch")
        stats = [
            ("STATUS PEJUANG", (255, 210, 90)),
            (f"Nama: {self.player.name}", (235, 240, 245)),
            (f"Lv.{self.player.level} EXP {self.player.exp}/{self.player.next_exp}", (110, 205, 255)),
            (f"HP: {self.player.hp}/{self.player.max_hp}", (65, 200, 115)),
            (f"MP: {self.player.mp}/{self.player.max_mp}", (70, 145, 245)),
            (f"ATK:{self.player.get_total_atk()} DEF:{self.player.base_def}", (235, 240, 245)),
            (f"Wpn:{self.player.weapon_name[:14]}", (200, 205, 215)),
            (f"Nano-Patch: x{potions}", (200, 205, 215)),
        ]
        for idx, (text, color) in enumerate(stats):
            surf = self.font.render(text, False, color)
            surface.blit(surf, (26, 34 + idx * 17))

        # Kolom Kanan: Aksi Menu
        for idx, opt in enumerate(self.options):
            is_sel = idx == self.selected_idx
            prefix = "> " if is_sel else "  "
            color = (255, 220, 95) if is_sel else (225, 230, 235)
            surf = self.font.render(prefix + opt, False, color)
            surface.blit(surf, (202, 42 + idx * 22))

        # Pesan Feedback di bagian bawah
        if self.feedback:
            fb_surf = self.font.render(self.feedback, False, (120, 235, 160))
            surface.blit(fb_surf, (26, box.bottom - 18))