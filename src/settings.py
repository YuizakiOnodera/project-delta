# Resolusi asli pixel art (rasio 4:3 ala SNES/GBA)
NATIVE_WIDTH = 320
NATIVE_HEIGHT = 240
SCALE = 3

WINDOW_WIDTH = NATIVE_WIDTH * SCALE
WINDOW_HEIGHT = NATIVE_HEIGHT * SCALE
FPS = 60
TILE_SIZE = 16

# Palet Warna Retro
COLORS = {
    "bg": (24, 28, 36),
    "grass": (76, 145, 65),
    "grass_detail": (62, 125, 53),
    "path": (194, 166, 118),
    "wall": (45, 68, 54),
    "wall_top": (64, 96, 74),
    "chest": (214, 146, 46),
    "player": (66, 135, 245),
    "player_border": (25, 42, 86),
    "eye": (255, 255, 255),
}