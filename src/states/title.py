import sys
import pygame
from src.settings import NATIVE_WIDTH, NATIVE_HEIGHT
from src.save_manager import has_save


class TitleState:
    def __init__(self, on_new_game, on_continue):
        self.on_new_game = on_new_game
        self.on_continue = on_continue
        self.save_exists = has_save()

        self.font_title = pygame.font.Font("assets/fonts/PressStart2P-Regular.ttf", 16)
        self.font = pygame.font.Font("assets/fonts/PressStart2P-Regular.ttf", 8)

        self.options = ["NEW GAME", "CONTINUE", "QUIT"]
        self.selected_idx = 1 if self.save_exists else 0

    def handle_event(self, event: pygame.event.Event):
        if event.type != pygame.KEYDOWN:
            return

        if event.key in (pygame.K_UP, pygame.K_w):
            self.selected_idx = (self.selected_idx - 1) % len(self.options)
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            self.selected_idx = (self.selected_idx + 1) % len(self.options)
        elif event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_z):
            choice = self.options[self.selected_idx]
            if choice == "NEW GAME":
                self.on_new_game()
            elif choice == "CONTINUE" and self.save_exists:
                self.on_continue()
            elif choice == "QUIT":
                pygame.quit()
                sys.exit()

    def update(self, dt: float):
        pass

    def draw(self, surface: pygame.Surface):
        surface.fill((14, 18, 28))

        # Bingkai dekoratif retro
        pygame.draw.rect(surface, (45, 65, 95), (12, 12, NATIVE_WIDTH - 24, NATIVE_HEIGHT - 24), 1)
        pygame.draw.line(surface, (214, 146, 46), (36, 76), (NATIVE_WIDTH - 36, 76), 1)

        # Judul Utama & Subjudul Lore
        title_surf = self.font_title.render("PROJECT DELTA", False, (255, 215, 85))
        title_x = (NATIVE_WIDTH - title_surf.get_width()) // 2
        surface.blit(title_surf, (title_x, 42))

        sub_surf = self.font.render("INDTECH RESISTANCE", False, (110, 205, 255))
        sub_x = (NATIVE_WIDTH - sub_surf.get_width()) // 2
        surface.blit(sub_surf, (sub_x, 62))

        # Menu Pilihan
        for idx, opt in enumerate(self.options):
            is_sel = idx == self.selected_idx
            is_disabled = opt == "CONTINUE" and not self.save_exists

            if is_disabled:
                color = (85, 95, 110)
            elif is_sel:
                color = (255, 220, 95)
            else:
                color = (225, 230, 235)

            prefix = "> " if is_sel else "  "
            opt_surf = self.font.render(prefix + opt, False, color)
            opt_x = (NATIVE_WIDTH - opt_surf.get_width()) // 2
            surface.blit(opt_surf, (opt_x, 112 + idx * 20))

        # Petunjuk Kontrol
        hint_surf = self.font.render("Z/ENTER: PILIH  ARROWS: GERAK", False, (140, 150, 170))
        hint_x = (NATIVE_WIDTH - hint_surf.get_width()) // 2
        surface.blit(hint_surf, (hint_x, NATIVE_HEIGHT - 30))