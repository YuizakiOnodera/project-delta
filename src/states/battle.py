import json
import random
from pathlib import Path
import pygame
from src.settings import NATIVE_WIDTH, NATIVE_HEIGHT
from src.entities.player import Player


class BattleState:
    def __init__(self, player: Player, enemy_id: str, on_battle_end):
        self.player = player
        self.enemy_id = enemy_id
        self.on_battle_end = on_battle_end

        enemies_data = self._load_json("data/enemies.json")
        self.items_data = self._load_json("data/items.json")
        enemy_template = enemies_data[enemy_id]

        self.enemy_name = enemy_template["name"]
        self.enemy_tier = enemy_template["tier"]
        self.enemy_max_hp = enemy_template["hp"]
        self.enemy_hp = enemy_template["hp"]
        self.enemy_atk = enemy_template["atk"]
        self.enemy_def = enemy_template["def"]
        self.enemy_exp = enemy_template["exp"]

        self.font = pygame.font.Font("assets/fonts/PressStart2P-Regular.ttf", 8)
        self.font_large = pygame.font.Font("assets/fonts/PressStart2P-Regular.ttf", 10)

        self.options = ["Attack", "Delta Slash (8 MP)", "Nano-Patch", "Flee"]
        self.selected_idx = 0

        # Fase pertarungan: PLAYER_MENU | MESSAGE | ENEMY_TURN | EXIT_WIN | EXIT_LOSE
        self.phase = "MESSAGE"
        self.next_phase = "PLAYER_MENU"
        self.messages: list[str] = [f"{self.enemy_name} menghadang jalanmu!"]
        self.shake_timer = 0.0

    def _load_json(self, relative_path: str) -> dict:
        with Path(relative_path).open("r", encoding="utf-8") as f:
            return json.load(f)

    def _queue_messages(self, lines: list[str], next_phase: str):
        self.messages = lines
        self.phase = "MESSAGE"
        self.next_phase = next_phase

    def _execute_player_action(self):
        choice = self.selected_idx

        # 0: Basic Attack
        if choice == 0:
            raw_dmg = self.player.get_total_atk() - self.enemy_def + random.randint(-1, 2)
            dmg = max(1, raw_dmg)
            self.enemy_hp = max(0, self.enemy_hp - dmg)
            self.shake_timer = 0.2
            msgs = [f"Kamu menyerang dengan {self.player.weapon_name} ({dmg} DMG)!"]
            if self.player.is_tekad_baja_active():
                msgs.insert(0, "Tekad Baja WNI menyala! Serangan menguat!")
            self._check_enemy_defeated(msgs)

        # 1: Delta Slash (Skill khusus)
        elif choice == 1:
            cost = 8
            if self.player.mp < cost:
                self._queue_messages(["MP tidak cukup untuk Delta Slash!"], "PLAYER_MENU")
                return
            self.player.mp -= cost
            pierce_def = self.enemy_def // 2
            dmg = max(3, int(self.player.get_total_atk() * 1.5) - pierce_def)
            self.enemy_hp = max(0, self.enemy_hp - dmg)
            self.shake_timer = 0.25
            msgs = [
                "Kamu melepaskan teknik [DELTA SLASH]!",
                f"Pertahanan musuh ditembus! {dmg} DMG!",
            ]
            self._check_enemy_defeated(msgs)

        # 2: Gunakan Nano-Patch
        elif choice == 2:
            if "nano_patch" not in self.player.inventory:
                self._queue_messages(["Stok Nano-Patch habis!"], "PLAYER_MENU")
                return
            self.player.inventory.remove("nano_patch")
            heal = self.items_data["nano_patch"]["heal_hp"]
            old_hp = self.player.hp
            self.player.hp = min(self.player.max_hp, self.player.hp + heal)
            recovered = self.player.hp - old_hp
            self._queue_messages(
                [f"Menggunakan Nano-Patch! Memulihkan {recovered} HP."],
                "ENEMY_TURN",
            )

        # 3: Flee (Kabur)
        elif choice == 3:
            if self.enemy_tier == "mini_boss":
                self._queue_messages(
                    ["Tidak bisa kabur dari komandan rezim Wowox!"], "PLAYER_MENU"
                )
            elif random.random() < 0.75:
                self._queue_messages(["Berhasil meloloskan diri dari patroli!"], "EXIT_WIN")
            else:
                self._queue_messages(["Gagal kabur! Musuh menutup jalur!"], "ENEMY_TURN")

    def _check_enemy_defeated(self, msgs: list[str]):
        if self.enemy_hp <= 0:
            msgs.append(f"{self.enemy_name} tumbang! +{self.enemy_exp} EXP.")
            if self.player.gain_exp(self.enemy_exp):
                msgs.append(f"LEVEL UP! Kamu naik ke Level {self.player.level}!")
            self._queue_messages(msgs, "EXIT_WIN")
        else:
            self._queue_messages(msgs, "ENEMY_TURN")

    def _execute_enemy_turn(self):
        msgs: list[str] = []

        # AI khusus Commander Lickers (Mini-Boss)
        if self.enemy_id == "lickers":
            if self.enemy_hp < self.enemy_max_hp * 0.45 and random.random() < 0.45:
                heal = 25
                self.enemy_hp = min(self.enemy_max_hp, self.enemy_hp + heal)
                self.enemy_def += 1
                msgs.append("Lickers menjilat suplai Wowox! Pulih 25 HP & +1 DEF!")
                self._queue_messages(msgs, "PLAYER_MENU")
                return

            if self.player.hp < self.player.max_hp * 0.5:
                dmg = max(2, int(self.enemy_atk * 1.4) - self.player.base_def)
                msgs.append(f"Lickers melancarkan Opportunist Strike! {dmg} DMG!")
            else:
                dmg = max(1, self.enemy_atk - self.player.base_def)
                msgs.append(f"Commander Lickers menyerangmu! {dmg} DMG!")

        # AI khusus Terwok (Elite)
        elif self.enemy_id == "terwok":
            if random.random() < 0.35:
                self.enemy_def += 2
                msgs.append("Terwok mengaktifkan Riot Guard! DEF meningkat!")
                self._queue_messages(msgs, "PLAYER_MENU")
                return
            dmg = max(1, int(self.enemy_atk * 1.2) - self.player.base_def)
            msgs.append(f"Terwok menghantam dengan Suppressive Bash! {dmg} DMG!")

        # AI standar Bazer (Grunt)
        else:
            dmg = max(1, self.enemy_atk - self.player.base_def + random.randint(-1, 1))
            msgs.append(f"Bazer Patrol menembak! {dmg} DMG!")

        self.player.hp = max(0, self.player.hp - dmg)
        if self.player.hp <= 0:
            msgs.append("Kamu kehabisan tenaga... Namun tekad Indtech belum padam!")
            self._queue_messages(msgs, "EXIT_LOSE")
        else:
            self._queue_messages(msgs, "PLAYER_MENU")

    def handle_event(self, event: pygame.event.Event):
        if event.type != pygame.KEYDOWN:
            return

        if self.phase == "MESSAGE":
            if event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_z):
                self.messages.pop(0)
                if not self.messages:
                    if self.next_phase == "ENEMY_TURN":
                        self._execute_enemy_turn()
                    elif self.next_phase == "EXIT_WIN":
                        self.on_battle_end(victory=True, is_boss=(self.enemy_tier == "mini_boss"))
                    elif self.next_phase == "EXIT_LOSE":
                        self.on_battle_end(victory=False, is_boss=False)
                    else:
                        self.phase = "PLAYER_MENU"

        elif self.phase == "PLAYER_MENU":
            if event.key in (pygame.K_UP, pygame.K_w):
                self.selected_idx = (self.selected_idx - 1) % len(self.options)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.selected_idx = (self.selected_idx + 1) % len(self.options)
            elif event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_z):
                self._execute_player_action()

    def update(self, dt: float):
        if self.shake_timer > 0:
            self.shake_timer = max(0.0, self.shake_timer - dt)

    def _draw_bar(self, surface: pygame.Surface, x: int, y: int, w: int, h: int, current: int, maximum: int, color: tuple[int, int, int]):
        pygame.draw.rect(surface, (35, 40, 52), (x, y, w, h))
        ratio = max(0.0, min(1.0, current / max(1, maximum)))
        pygame.draw.rect(surface, color, (x, y, int(w * ratio), h))
        pygame.draw.rect(surface, (180, 190, 210), (x, y, w, h), 1)

    def _draw_enemy_sprite(self, surface: pygame.Surface, cx: int, cy: int):
        offset_x = random.randint(-2, 2) if self.shake_timer > 0 else 0
        x, y = cx + offset_x, cy

        if self.enemy_id == "bazer":
            # Drone patroli kecil warna oranye-merah
            pygame.draw.rect(surface, (210, 95, 45), (x - 14, y - 12, 28, 24))
            pygame.draw.rect(surface, (255, 220, 80), (x - 8, y - 4, 16, 6))
        elif self.enemy_id == "terwok":
            # Pasukan elit berperisai ungu-baja
            pygame.draw.rect(surface, (115, 65, 165), (x - 18, y - 18, 36, 36))
            pygame.draw.rect(surface, (70, 180, 220), (x - 22, y - 14, 6, 28))
            pygame.draw.rect(surface, (255, 70, 90), (x - 8, y - 8, 16, 5))
        else:
            # Commander Lickers: baju zirah merah tua dengan aksen emas Wowox
            pygame.draw.rect(surface, (185, 35, 55), (x - 22, y - 22, 44, 44))
            pygame.draw.rect(surface, (245, 195, 55), (x - 22, y - 22, 44, 44), 2)
            pygame.draw.rect(surface, (255, 240, 120), (x - 12, y - 8, 24, 6))

    def draw(self, surface: pygame.Surface):
        # Latar arena reruntuhan Indtech malam hari
        surface.fill((18, 22, 32))
        pygame.draw.rect(surface, (28, 35, 48), (0, 95, NATIVE_WIDTH, 55))

        # Info & HP Musuh di bagian atas
        enemy_title = self.font_large.render(self.enemy_name, False, (255, 225, 130))
        surface.blit(enemy_title, (16, 12))
        self._draw_bar(surface, 16, 28, 120, 8, self.enemy_hp, self.enemy_max_hp, (220, 65, 75))
        hp_label = self.font.render(f"HP {self.enemy_hp}/{self.enemy_max_hp}", False, (210, 215, 225))
        surface.blit(hp_label, (142, 27))

        # Sprite Musuh
        self._draw_enemy_sprite(surface, NATIVE_WIDTH // 2, 82)

        # Panel Bawah (Status Pemain + Menu Aksi / Pesan)
        panel_rect = pygame.Rect(6, 142, NATIVE_WIDTH - 12, 92)
        pygame.draw.rect(surface, (14, 18, 26), panel_rect)
        pygame.draw.rect(surface, (200, 210, 225), panel_rect, 1)

        # Kolom Kiri: Status Pemain (maksimal 13 karakter agar tidak melewati garis x=126)
        p_title = self.font.render(f"{self.player.name} Lv.{self.player.level}", False, (110, 205, 255))
        surface.blit(p_title, (14, 149))

        self._draw_bar(surface, 14, 163, 95, 7, self.player.hp, self.player.max_hp, (65, 200, 115))
        surface.blit(self.font.render(f"HP {self.player.hp}/{self.player.max_hp}", False, (230, 235, 240)), (14, 173))

        self._draw_bar(surface, 14, 187, 95, 7, self.player.mp, self.player.max_mp, (70, 145, 245))
        surface.blit(self.font.render(f"MP {self.player.mp}/{self.player.max_mp}", False, (230, 235, 240)), (14, 197))

        if self.player.is_tekad_baja_active():
            buff_txt = self.font.render("[TEKAD BAJA!]", False, (255, 190, 60))
            surface.blit(buff_txt, (14, 214))
        else:
            wpn_txt = self.font.render(self.player.weapon_name[:13], False, (165, 175, 190))
            surface.blit(wpn_txt, (14, 214))

        # Garis pemisah vertikal
        pygame.draw.line(surface, (110, 120, 140), (126, 146), (126, 229), 1)

        # Kolom Kanan: Menu Pilihan atau Log Pertarungan
        if self.phase == "PLAYER_MENU":
            potion_count = self.player.inventory.count("nano_patch")
            display_options = [
                "Attack",
                "Delta Slash (8 MP)",
                f"Nano-Patch (x{potion_count})",
                "Flee",
            ]
            for idx, opt in enumerate(display_options):
                is_sel = idx == self.selected_idx
                prefix = "> " if is_sel else "  "
                color = (255, 220, 95) if is_sel else (225, 230, 235)
                opt_surf = self.font.render(prefix + opt, False, color)
                surface.blit(opt_surf, (136, 152 + idx * 18))
        elif self.messages:
            words = self.messages[0].split(" ")
            lines, cur = [], ""
            line_height = self.font.get_linesize() + 4
            for i, line in enumerate(lines[:3]):
                surface.blit(self.font.render(line, False, (240, 244, 248)), (136, 154 + i * line_height))
            for w in words:
                test = f"{cur} {w}".strip()
                if self.font.size(test)[0] <= 170:
                    cur = test
                else:
                    lines.append(cur)
                    cur = w
            if cur:
                lines.append(cur)

            for i, line in enumerate(lines[:3]):
                surface.blit(self.font.render(line, False, (240, 244, 248)), (136, 154 + i * 16))
            surface.blit(self.font.render("▼", False, (120, 220, 255)), (NATIVE_WIDTH - 20, 215))