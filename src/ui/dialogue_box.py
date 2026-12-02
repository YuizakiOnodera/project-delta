import pygame
from src.settings import NATIVE_WIDTH, NATIVE_HEIGHT


class DialogueBox:
    def __init__(self):
        self.active = False
        self.speaker = ""
        self.lines: list[str] = []
        self.line_index = 0
        self.char_index = 0.0
        self.typing_speed = 45.0  # Karakter per detik
        self.on_complete = None
        self.font = pygame.font.Font("assets/fonts/PressStart2P-Regular.ttf", 8)

    def start(self, speaker: str, lines: list[str], on_complete=None):
        self.active = True
        self.speaker = speaker
        self.lines = lines
        self.line_index = 0
        self.char_index = 0.0
        self.on_complete = on_complete

    def advance(self):
        if not self.active:
            return

        current_text = self.lines[self.line_index]
        # Jika teks masih mengetik, langsung tampilkan penuh
        if int(self.char_index) < len(current_text):
            self.char_index = float(len(current_text))
            return

        # Lanjut ke baris berikutnya atau tutup kotak dialog
        self.line_index += 1
        if self.line_index < len(self.lines):
            self.char_index = 0.0
        else:
            self.active = False
            if self.on_complete:
                callback = self.on_complete
                self.on_complete = None
                callback()

    def update(self, dt: float):
        if not self.active:
            return
        current_text = self.lines[self.line_index]
        if int(self.char_index) < len(current_text):
            self.char_index = min(
                float(len(current_text)), self.char_index + self.typing_speed * dt
            )

    def _wrap_text(self, text: str, max_width: int) -> list[str]:
        words = text.split(" ")
        wrapped: list[str] = []
        current = ""
        for word in words:
            test = f"{current} {word}".strip()
            if self.font.size(test)[0] <= max_width:
                current = test
            else:
                if current:
                    wrapped.append(current)
                current = word
        if current:
            wrapped.append(current)
        return wrapped

    def draw(self, surface: pygame.Surface):
        if not self.active:
            return

        box_rect = pygame.Rect(8, NATIVE_HEIGHT - 64, NATIVE_WIDTH - 16, 56)
        pygame.draw.rect(surface, (16, 20, 30), box_rect)
        pygame.draw.rect(surface, (220, 225, 235), box_rect, 1)

        # Tag nama pembicara
        if self.speaker:
            name_surf = self.font.render(self.speaker, False, (255, 210, 90))
            tag_rect = pygame.Rect(14, box_rect.y - 12, name_surf.get_width() + 8, 13)
            pygame.draw.rect(surface, (28, 36, 54), tag_rect)
            pygame.draw.rect(surface, (255, 210, 90), tag_rect, 1)
            surface.blit(name_surf, (tag_rect.x + 4, tag_rect.y + 2))

        # Render teks yang sedang diketik
        visible_text = self.lines[self.line_index][: int(self.char_index)]
        wrapped_lines = self._wrap_text(visible_text, box_rect.width - 16)
        line_height = self.font.get_linesize()
        
        for idx, line in enumerate(wrapped_lines[:3]):
            text_surf = self.font.render(line, False, (240, 244, 248))
            surface.blit(text_surf, (box_rect.x + 8, box_rect.y + 8 + idx * 14))

        # Indikator lanjut jika teks selesai diketik
        if int(self.char_index) >= len(self.lines[self.line_index]):
            indicator = self.font.render("▼", False, (120, 220, 255))
            surface.blit(indicator, (box_rect.right - 14, box_rect.bottom - 14))