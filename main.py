import pygame
import random
import math
import sys

pygame.init()

WIDTH, HEIGHT = 950, 650
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Voxel Zen Garden Nocturne — Fireworks Reflections")
clock = pygame.time.Clock()

# Palette Voxel Jardin Zen Nocturne
NIGHT_SKY = (14, 18, 38)
DAWN_SKY = (68, 62, 104)
MOON_CREAM = (252, 244, 212)
MOUNTAIN_FAR = (28, 36, 62)
MOUNTAIN_NEAR = (38, 48, 74)
MOSS_DARK = (34, 62, 54)
MOSS_LIGHT = (56, 96, 76)
WATER_DEEP = (20, 48, 76)
WATER_SHALLOW = (34, 78, 108)
BRIDGE_RED = (186, 64, 62)
BRIDGE_DARK = (126, 38, 42)
STONE_GRAY = (128, 134, 148)
STONE_DARK = (86, 92, 106)
STONE_LIGHT = (162, 168, 182)
MIST_NIGHT = (206, 224, 248)
MIST_DAWN = (242, 222, 232)
LANTERN_GLOW = (255, 206, 106)
PAVILION_ROOF = (44, 48, 68)
PAVILION_WOOD = (92, 58, 48)
SHOJI_WARM = (255, 214, 132)
SHOJI_DIM = (92, 82, 92)
STEAM_SOFT = (236, 242, 255)
FIREFLY_CORE = (255, 246, 168)
FIREFLY_GLOW = (255, 214, 92)
SAKURA_PINK = (248, 174, 204)
SAKURA_LIGHT = (255, 214, 230)
TRUNK_BROWN = (78, 52, 46)
BAMBOO_GREEN = (118, 168, 92)
OUTLINE = (16, 16, 26)
TEXT_COLOR = (246, 246, 255)
GOLD = (255, 216, 118)
GRAY = (154, 162, 192)

FIREWORK_PALETTES = [
    [(255, 168, 206), (255, 224, 238), (255, 216, 118)],  # Sakura & Or
    [(142, 238, 206), (214, 255, 242), (132, 198, 255)],  # Menthe & Ciel
    [(198, 164, 255), (236, 218, 255), (255, 168, 206)],  # Lavande & Rose
    [(255, 218, 108), (255, 246, 192), (255, 136, 98)],   # Or & Corail
]

KOI_PALETTES = [
    {"body": (255, 116, 76), "spot": (252, 246, 238)},
    {"body": (252, 246, 238), "spot": (232, 74, 72)},
    {"body": (255, 204, 92), "spot": (255, 132, 74)},
]

font_title = pygame.font.SysFont("Arial", 20, bold=True)
font_small = pygame.font.SysFont("Arial", 14)


class WaterGlow:
    def __init__(self, x, y, color):
        self.x = float(x)
        self.y = float(y)
        self.color = color
        self.life = 46
        self.max_life = 46
        self.radius = 68

    def update(self):
        self.life -= 1

    def draw(self, surface, pond_rect):
        if self.life <= 0:
            return
        t = self.life / self.max_life
        alpha = int(58 * t)
        rx = max(pond_rect.left + 30, min(pond_rect.right - 30, int(self.x)))
        ry = max(pond_rect.top + 30, min(pond_rect.bottom - 30, int(self.y)))
        s = pygame.Surface((self.radius * 2, self.radius), pygame.SRCALPHA)
        pygame.draw.ellipse(s, (*self.color, alpha), (0, 0, self.radius * 2, self.radius))
        surface.blit(s, (rx - self.radius, ry - self.radius // 2))


class FireworkParticle:
    def __init__(self, x, y, vx, vy, color, size=5):
        self.x = float(x)
        self.y = float(y)
        self.vx = float(vx)
        self.vy = float(vy)
        self.color = color
        self.size = size
        self.life = random.randint(42, 68)
        self.max_life = self.life

    def update(self):
        self.vx *= 0.97
        self.vy *= 0.97
        self.vy += 0.055
        self.x += self.vx
        self.y += self.vy
        self.life -= 1

    def draw(self, surface):
        if self.life <= 0:
            return
        alpha = max(0, min(255, int((self.life / self.max_life) * 255)))
        sz = self.size
        s = pygame.Surface((sz + 6, sz + 6), pygame.SRCALPHA)
        pygame.draw.rect(s, (*self.color, alpha // 3), (0, 0, sz + 6, sz + 6))
        pygame.draw.rect(s, (*self.color, alpha), (3, 3, sz, sz))
        surface.blit(s, (int(self.x) - (sz + 6) // 2, int(self.y) - (sz + 6) // 2))


def draw_firework_reflections(surface, pond_rect, fw_particles, water_glows, ticks):
    # Halos diffus des explosions à la surface de l'eau
    for wg in water_glows:
        wg.draw(surface, pond_rect)

    # Reflet miroir légèrement ondulé de chaque particule
    for fp in fw_particles:
        if fp.life <= 0:
            continue
        # Projection verticale du ciel (0..260) vers le bassin (pond_rect.top..bottom)
        norm_y = max(0.0, min(1.0, (260.0 - fp.y) / 220.0))
        wave_x = math.sin(ticks * 0.008 + fp.y * 0.12) * 6.0
        rx = int(fp.x + wave_x)
        ry = int(pond_rect.top + 28 + norm_y * (pond_rect.height - 56))
        if not pond_rect.inflate(-14, -14).collidepoint(rx, ry):
            continue

        alpha = max(0, min(125, int((fp.life / fp.max_life) * 115)))
        w = max(4, fp.size + 4)
        h = 3
        s = pygame.Surface((w, h), pygame.SRCALPHA)
        s.fill((*fp.color, alpha))
        surface.blit(s, (rx - w // 2, ry - h // 2))


class FireworkRocket:
    def __init__(self, x, target_y, palette=None):
        self.x = float(x)
        self.y = 305.0
        self.target_y = float(target_y)
        self.vy = random.uniform(-6.2, -4.8)
        self.palette = palette if palette else random.choice(FIREWORK_PALETTES)
        self.trail = []
        self.exploded = False

    def update(self, particles, water_glows, pond_rect):
        if self.exploded:
            return
        self.trail.append((self.x, self.y))
        if len(self.trail) > 6:
            self.trail.pop(0)
        self.y += self.vy
        if self.y <= self.target_y:
            self.exploded = True
            norm_y = max(0.0, min(1.0, (260.0 - self.y) / 220.0))
            ry = pond_rect.top + 28 + norm_y * (pond_rect.height - 56)
            water_glows.append(WaterGlow(self.x, ry, self.palette[0]))

            count = random.randint(24, 34)
            for i in range(count):
                ang = (math.pi * 2 / count) * i + random.uniform(-0.12, 0.12)
                speed = random.uniform(1.6, 3.8)
                col = random.choice(self.palette)
                particles.append(
                    FireworkParticle(
                        self.x,
                        self.y,
                        math.cos(ang) * speed,
                        math.sin(ang) * speed,
                        col,
                        size=random.choice([4, 5, 6]),
                    )
                )

    def draw(self, surface):
        if self.exploded:
            return
        for idx, (tx, ty) in enumerate(self.trail):
            alpha = int(180 * (idx + 1) / max(1, len(self.trail)))
            s = pygame.Surface((6, 6), pygame.SRCALPHA)
            s.fill((*GOLD, alpha))
            surface.blit(s, (int(tx) - 3, int(ty) - 3))
        pygame.draw.rect(surface, OUTLINE, (int(self.x) - 3, int(self.y) - 5, 6, 10))
        pygame.draw.rect(surface, self.palette[0], (int(self.x) - 2, int(self.y) - 4, 4, 8))


class LowMist:
    def __init__(self, x, y, width, height, speed, alpha):
        self.x = float(x)
        self.y = float(y)
        self.width = int(width)
        self.height = int(height)
        self.speed = speed
        self.base_alpha = alpha
        self.phase = random.uniform(0, math.pi * 2)

    def update(self):
        self.x += self.speed
        self.phase += 0.015
        if self.x > WIDTH + 40:
            self.x = -float(self.width + 40)
        elif self.x < -self.width - 40:
            self.x = float(WIDTH + 40)

    def draw(self, surface, dawn_mode):
        col = MIST_DAWN if dawn_mode else MIST_NIGHT
        pulse = 0.78 + 0.22 * math.sin(self.phase)
        alpha = int(self.base_alpha * pulse * (1.25 if dawn_mode else 1.0))
        alpha = max(0, min(90, alpha))

        s = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        pygame.draw.rect(s, (*col, alpha), (0, 2, self.width, self.height - 4))
        pygame.draw.rect(s, (*col, max(0, alpha // 2)), (18, 0, max(10, self.width - 36), self.height))
        surface.blit(s, (int(self.x), int(self.y)))


class TeaSteam:
    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)
        self.vx = random.uniform(-0.22, 0.28)
        self.vy = random.uniform(-0.9, -0.45)
        self.size = random.choice([5, 7])
        self.life = 52
        self.max_life = 52

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1

    def draw(self, surface):
        if self.life <= 0:
            return
        alpha = max(0, min(145, int((self.life / self.max_life) * 145)))
        s = pygame.Surface((self.size + 4, self.size + 4), pygame.SRCALPHA)
        pygame.draw.rect(s, (*STEAM_SOFT, alpha), (2, 2, self.size, self.size))
        surface.blit(s, (int(self.x) - self.size // 2, int(self.y) - self.size // 2))


class TeaPavilion:
    def __init__(self, x, base_y):
        self.x = int(x)
        self.base_y = int(base_y)
        self.lit = True
        self.boost = 0
        self.phase = 0.0

    def get_rect(self):
        return pygame.Rect(self.x - 76, self.base_y - 118, 152, 118)

    def toggle_or_flare(self):
        if self.boost > 0:
            self.lit = not self.lit
            self.boost = 40 if self.lit else 0
        else:
            self.lit = True
            self.boost = 55

    def update(self):
        self.phase += 0.05
        if self.boost > 0:
            self.boost -= 1

    def draw(self, surface):
        x, y = self.x, self.base_y
        flicker = 0.92 + 0.08 * math.sin(self.phase * 1.4)

        if self.lit:
            glow_w, glow_h = 220, 140
            glow = pygame.Surface((glow_w, glow_h), pygame.SRCALPHA)
            alpha = 68 if self.boost > 0 else 36
            pygame.draw.rect(glow, (*LANTERN_GLOW, int(alpha * flicker)), (20, 18, glow_w - 40, glow_h - 32))
            surface.blit(glow, (x - glow_w // 2, y - 116))

        pygame.draw.rect(surface, OUTLINE, (x - 70, y - 18, 140, 18))
        pygame.draw.rect(surface, PAVILION_WOOD, (x - 66, y - 15, 132, 12))

        for px in (x - 58, x - 20, x + 22, x + 54):
            pygame.draw.rect(surface, OUTLINE, (px, y - 78, 8, 62))
            pygame.draw.rect(surface, PAVILION_WOOD, (px + 2, y - 76, 4, 58))

        pane_col = (255, 228, 154) if (self.lit and self.boost > 0) else (SHOJI_WARM if self.lit else SHOJI_DIM)
        for px in (x - 50, x + 30):
            pygame.draw.rect(surface, OUTLINE, (px, y - 72, 24, 48))
            pygame.draw.rect(surface, pane_col, (px + 3, y - 69, 18, 42))
            pygame.draw.line(surface, PAVILION_WOOD, (px + 12, y - 69), (px + 12, y - 27), 2)
            pygame.draw.line(surface, PAVILION_WOOD, (px + 3, y - 48), (px + 21, y - 48), 2)

        pygame.draw.rect(surface, OUTLINE, (x - 16, y - 66, 34, 48))
        pygame.draw.rect(surface, (42, 28, 34) if not self.lit else (112, 74, 54), (x - 13, y - 63, 28, 44))
        pygame.draw.rect(surface, OUTLINE, (x - 10, y - 30, 22, 12))
        pygame.draw.rect(surface, PAVILION_WOOD, (x - 8, y - 28, 18, 8))

        roof_pts = [
            (x - 86, y - 76),
            (x - 42, y - 112),
            (x + 42, y - 112),
            (x + 86, y - 76),
        ]
        pygame.draw.polygon(surface, PAVILION_ROOF, roof_pts)
        pygame.draw.polygon(surface, OUTLINE, roof_pts, 3)
        pygame.draw.rect(surface, GOLD, (x - 46, y - 116, 92, 6))

        swing = int(math.sin(self.phase) * 4)
        lx, ly = x + swing, y - 72
        pygame.draw.line(surface, OUTLINE, (x, y - 82), (lx, ly), 2)
        pygame.draw.rect(surface, OUTLINE, (lx - 7, ly, 14, 18))
        pygame.draw.rect(surface, LANTERN_GLOW if self.lit else SHOJI_DIM, (lx - 5, ly + 2, 10, 14))


class GoldenFirefly:
    def __init__(self, anchor_x, anchor_y, radius_x=78, radius_y=44, excited=0):
        self.anchor_x = float(anchor_x)
        self.anchor_y = float(anchor_y)
        self.radius_x = float(radius_x)
        self.radius_y = float(radius_y)
        self.phase_x = random.uniform(0, math.pi * 2)
        self.phase_y = random.uniform(0, math.pi * 2)
        self.blink_phase = random.uniform(0, math.pi * 2)
        self.speed_x = random.uniform(0.011, 0.022)
        self.speed_y = random.uniform(0.015, 0.028)
        self.excited = excited
        self.x = self.anchor_x
        self.y = self.anchor_y

    def excite(self, frames=90):
        self.excited = max(self.excited, frames)

    def update(self):
        boost = 1.8 if self.excited > 0 else 1.0
        if self.excited > 0:
            self.excited -= 1
        self.phase_x = (self.phase_x + self.speed_x * boost) % (math.pi * 2)
        self.phase_y = (self.phase_y + self.speed_y * boost) % (math.pi * 2)
        self.blink_phase = (self.blink_phase + 0.065 * boost) % (math.pi * 2)
        self.x = self.anchor_x + math.cos(self.phase_x) * self.radius_x
        self.y = self.anchor_y + math.sin(self.phase_y) * self.radius_y

    def draw(self, surface, dawn_mode):
        pulse = 0.5 + 0.5 * math.sin(self.blink_phase)
        visibility = 0.45 if dawn_mode else 1.0
        alpha = int((35 + (145 if self.excited > 0 else 95) * pulse) * visibility)
        radius = 18 if self.excited > 0 else 13

        halo = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(halo, (*FIREFLY_GLOW, alpha), (radius, radius), radius)
        surface.blit(halo, (int(self.x) - radius, int(self.y) - radius))

        ix, iy = int(self.x), int(self.y)
        pygame.draw.rect(surface, OUTLINE, (ix - 3, iy - 3, 6, 6))
        pygame.draw.rect(surface, FIREFLY_CORE if pulse > 0.35 else FIREFLY_GLOW, (ix - 2, iy - 2, 4, 4))


class Ripple:
    def __init__(self, x, y, max_r=42):
        self.x = float(x)
        self.y = float(y)
        self.radius = 4.0
        self.max_r = float(max_r)
        self.alpha = 180

    def update(self):
        self.radius += 0.65
        self.alpha = max(0, int(180 * (1.0 - self.radius / self.max_r)))

    def draw(self, surface):
        if self.alpha <= 0:
            return
        size = int(self.radius * 2) + 6
        s = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.rect(s, (190, 232, 255, self.alpha), (3, 3, size - 6, size - 6), 2)
        surface.blit(s, (int(self.x - size // 2), int(self.y - size // 2)))


class SakuraPetal:
    def __init__(self, x=None, y=None):
        self.x = float(x if x is not None else random.randint(40, WIDTH - 40))
        self.y = float(y if y is not None else random.randint(-40, 260))
        self.vx = random.uniform(-0.85, -0.25)
        self.vy = random.uniform(0.55, 1.15)
        self.phase = random.uniform(0, math.pi * 2)
        self.color = random.choice([SAKURA_PINK, SAKURA_LIGHT])

    def update(self):
        self.phase += 0.07
        self.x += self.vx + math.sin(self.phase) * 0.35
        self.y += self.vy
        if self.y > HEIGHT - 20 or self.x < -20:
            self.x = float(random.randint(WIDTH // 2, WIDTH + 60))
            self.y = float(random.randint(-30, 80))

    def draw(self, surface):
        ix, iy = int(self.x), int(self.y)
        pygame.draw.rect(surface, OUTLINE, (ix - 1, iy - 1, 7, 5))
        pygame.draw.rect(surface, self.color, (ix, iy, 5, 3))


class KoiFish:
    def __init__(self, center_x, center_y, rx, ry, speed, palette):
        self.cx = float(center_x)
        self.cy = float(center_y)
        self.rx = float(rx)
        self.ry = float(ry)
        self.angle = random.uniform(0, math.pi * 2)
        self.speed = speed
        self.palette = palette
        self.tail_phase = random.uniform(0, math.pi * 2)

    def update(self):
        self.angle = (self.angle + self.speed) % (math.pi * 2)
        self.tail_phase += 0.25

    def draw(self, surface):
        x = self.cx + math.cos(self.angle) * self.rx
        y = self.cy + math.sin(self.angle) * self.ry
        dx = -math.sin(self.angle) * self.rx
        dy = math.cos(self.angle) * self.ry
        heading = math.atan2(dy, dx)

        ix, iy = int(x), int(y)
        wag = math.sin(self.tail_phase) * 4.5
        tx = int(ix - math.cos(heading) * 14 + math.cos(heading + math.pi / 2) * wag)
        ty = int(iy - math.sin(heading) * 14 + math.sin(heading + math.pi / 2) * wag)

        pygame.draw.line(surface, OUTLINE, (ix, iy), (tx, ty), 6)
        pygame.draw.line(surface, self.palette["body"], (ix, iy), (tx, ty), 4)
        pygame.draw.rect(surface, OUTLINE, (ix - 6, iy - 5, 12, 10))
        pygame.draw.rect(surface, self.palette["body"], (ix - 5, iy - 4, 10, 8))
        pygame.draw.rect(surface, self.palette["spot"], (ix - 2, iy - 3, 5, 5))


class StoneLantern:
    def __init__(self, x, base_y, scale=1.0):
        self.x = int(x)
        self.base_y = int(base_y)
        self.scale = scale
        self.boost = 0
        self.phase = random.uniform(0, math.pi * 2)

    def get_rect(self):
        w = int(38 * self.scale)
        h = int(74 * self.scale)
        return pygame.Rect(self.x - w // 2, self.base_y - h, w, h)

    def flare(self):
        self.boost = 45

    def update(self):
        self.phase += 0.08
        if self.boost > 0:
            self.boost -= 1

    def draw(self, surface):
        s = self.scale
        flicker = 0.85 + 0.15 * math.sin(self.phase)
        glow_r = int((46 if self.boost > 0 else 30) * s * flicker)
        glow = pygame.Surface((glow_r * 2, glow_r * 2), pygame.SRCALPHA)
        pygame.draw.circle(glow, (*LANTERN_GLOW, 68 if self.boost > 0 else 38), (glow_r, glow_r), glow_r)
        surface.blit(glow, (self.x - glow_r, self.base_y - int(48 * s) - glow_r))

        pygame.draw.rect(surface, OUTLINE, (self.x - int(14 * s), self.base_y - int(12 * s), int(28 * s), int(12 * s)))
        pygame.draw.rect(surface, STONE_DARK, (self.x - int(12 * s), self.base_y - int(10 * s), int(24 * s), int(8 * s)))

        pygame.draw.rect(surface, OUTLINE, (self.x - int(7 * s), self.base_y - int(38 * s), int(14 * s), int(27 * s)))
        pygame.draw.rect(surface, STONE_GRAY, (self.x - int(5 * s), self.base_y - int(36 * s), int(10 * s), int(23 * s)))

        pygame.draw.rect(surface, OUTLINE, (self.x - int(13 * s), self.base_y - int(54 * s), int(26 * s), int(17 * s)))
        pygame.draw.rect(surface, LANTERN_GLOW, (self.x - int(10 * s), self.base_y - int(51 * s), int(20 * s), int(11 * s)))

        roof_w = int(38 * s)
        pygame.draw.polygon(
            surface,
            STONE_GRAY,
            [
                (self.x - roof_w // 2, self.base_y - int(54 * s)),
                (self.x, self.base_y - int(70 * s)),
                (self.x + roof_w // 2, self.base_y - int(54 * s)),
            ],
        )
        pygame.draw.polygon(
            surface,
            OUTLINE,
            [
                (self.x - roof_w // 2, self.base_y - int(54 * s)),
                (self.x, self.base_y - int(70 * s)),
                (self.x + roof_w // 2, self.base_y - int(54 * s)),
            ],
            2,
        )


def draw_stepping_stones(surface):
    left_path = [
        (162, 434, 24, 14),
        (194, 414, 26, 14),
        (228, 392, 24, 14),
        (264, 372, 28, 15),
        (304, 358, 26, 14),
        (344, 352, 28, 14),
        (376, 350, 22, 13),
    ]
    right_path = [
        (586, 350, 24, 13),
        (624, 354, 28, 14),
        (666, 360, 26, 14),
        (706, 366, 24, 13),
    ]
    for sx, sy, sw, sh in left_path + right_path:
        rect = pygame.Rect(sx - sw // 2, sy - sh // 2, sw, sh)
        pygame.draw.rect(surface, OUTLINE, rect.inflate(4, 4))
        pygame.draw.rect(surface, STONE_DARK, rect.move(0, 2))
        pygame.draw.rect(surface, STONE_GRAY, rect)
        pygame.draw.rect(surface, STONE_LIGHT, (rect.left + 3, rect.top + 2, rect.width - 8, 4))


def draw_sakura_tree(surface, x, base_y):
    pygame.draw.rect(surface, OUTLINE, (x - 18, base_y - 170, 36, 170))
    pygame.draw.rect(surface, TRUNK_BROWN, (x - 14, base_y - 166, 28, 164))
    pygame.draw.rect(surface, OUTLINE, (x - 68, base_y - 135, 58, 18))
    pygame.draw.rect(surface, TRUNK_BROWN, (x - 64, base_y - 132, 52, 12))

    clusters = [
        (-86, -168, 56, 38, SAKURA_PINK),
        (-36, -206, 72, 46, SAKURA_LIGHT),
        (28, -196, 68, 44, SAKURA_PINK),
        (68, -158, 52, 36, SAKURA_LIGHT),
        (-16, -236, 64, 38, SAKURA_LIGHT),
    ]
    for ox, oy, w, h, col in clusters:
        rx, ry = x + ox, base_y + oy
        pygame.draw.rect(surface, OUTLINE, (rx - 2, ry - 2, w + 4, h + 4))
        pygame.draw.rect(surface, col, (rx, ry, w, h))


def draw_bridge(surface, pond_rect):
    bx = pond_rect.centerx - 92
    by = pond_rect.top - 12
    for i in range(12):
        t = i / 11.0
        arch = int(math.sin(t * math.pi) * 26)
        px = bx + i * 16
        py = by - arch
        pygame.draw.rect(surface, OUTLINE, (px, py, 18, 16))
        pygame.draw.rect(surface, BRIDGE_RED, (px + 2, py + 2, 14, 10))
        pygame.draw.rect(surface, BRIDGE_DARK, (px + 2, py + 12, 14, 3))

    for px in (bx + 4, bx + 92, bx + 174):
        arch = int(math.sin(((px - bx) / 184.0) * math.pi) * 26)
        py = by - arch - 24
        pygame.draw.rect(surface, OUTLINE, (px, py, 8, 26))
        pygame.draw.rect(surface, BRIDGE_RED, (px + 2, py + 2, 4, 22))
        pygame.draw.rect(surface, GOLD, (px + 1, py - 3, 6, 5))


def draw_scene(
    surface,
    pavilion,
    lanterns,
    koi_list,
    ripples,
    petals,
    steam_list,
    fireflies,
    fireflies_on,
    mist_layers,
    mist_on,
    rockets,
    fw_particles,
    water_glows,
    dawn_mode,
    ticks,
):
    sky_col = DAWN_SKY if dawn_mode else NIGHT_SKY
    surface.fill(sky_col)

    if not dawn_mode:
        for i in range(28):
            sx = (i * 113 + 47) % (WIDTH - 60) + 30
            sy = (i * 53 + 29) % 185 + 20
            if math.sin(ticks * 0.003 + i) > -0.35:
                pygame.draw.rect(surface, (238, 244, 255), (sx, sy, 3, 3))

    pygame.draw.rect(surface, OUTLINE, (740, 56, 68, 68))
    pygame.draw.rect(surface, MOON_CREAM, (744, 60, 60, 60))

    # Feux d'artifice dans le ciel derrière les montagnes
    for rk in rockets:
        rk.draw(surface)
    for fp in fw_particles:
        fp.draw(surface)

    for i in range(14):
        mx = i * 74
        mh = 95 + int(math.sin(i * 1.1) * 28)
        pygame.draw.rect(surface, MOUNTAIN_FAR, (mx, 290 - mh, 78, mh + 30))
    for i in range(16):
        mx = i * 64
        mh = 58 + int(math.cos(i * 0.9) * 18)
        pygame.draw.rect(surface, MOUNTAIN_NEAR, (mx, 325 - mh, 68, mh + 30))

    pygame.draw.rect(surface, MOSS_DARK, (0, 315, WIDTH, HEIGHT - 315))
    for gx in range(0, WIDTH, 48):
        pygame.draw.rect(surface, MOSS_LIGHT, (gx, 325 + (gx % 3) * 8, 36, 12))

    draw_stepping_stones(surface)

    pond_rect = pygame.Rect(185, 365, 580, 225)
    pygame.draw.rect(surface, OUTLINE, pond_rect.inflate(10, 10))
    pygame.draw.rect(surface, STONE_GRAY, pond_rect.inflate(6, 6))
    pygame.draw.rect(surface, WATER_DEEP, pond_rect)
    pygame.draw.rect(surface, WATER_SHALLOW, pond_rect.inflate(-36, -36))

    # Reflet lunaire sur l'eau
    for ry in range(pond_rect.top + 35, pond_rect.bottom - 20, 26):
        offset = int(math.sin(ticks * 0.004 + ry) * 10)
        pygame.draw.rect(surface, (186, 214, 244), (pond_rect.centerx - 24 + offset, ry, 48, 4))

    # Reflet coloré des explosions de feux d'artifice à la surface du bassin
    draw_firework_reflections(surface, pond_rect, fw_particles, water_glows, ticks)

    for rp in ripples:
        rp.draw(surface)

    for lx, ly in [(255, 425), (675, 445), (315, 540), (630, 525)]:
        pygame.draw.rect(surface, OUTLINE, (lx - 12, ly - 8, 24, 16))
        pygame.draw.rect(surface, BAMBOO_GREEN, (lx - 10, ly - 6, 20, 12))
        pygame.draw.rect(surface, SAKURA_LIGHT, (lx - 3, ly - 3, 6, 6))

    for koi in koi_list:
        koi.draw(surface)

    draw_bridge(surface, pond_rect)

    if mist_on:
        for ml in mist_layers:
            ml.draw(surface, dawn_mode)

    tilt = math.sin(ticks * 0.0025) * 0.35
    bx, by = 148, 470
    end_x = int(bx + math.cos(tilt) * 58)
    end_y = int(by + math.sin(tilt) * 58)
    pygame.draw.line(surface, OUTLINE, (bx, by), (end_x, end_y), 10)
    pygame.draw.line(surface, BAMBOO_GREEN, (bx, by), (end_x, end_y), 6)

    pavilion.draw(surface)
    draw_sakura_tree(surface, 108, 345)

    for lt in lanterns:
        lt.draw(surface)

    for st in steam_list:
        st.draw(surface)

    for pt in petals:
        pt.draw(surface)

    if fireflies_on:
        for ff in fireflies:
            ff.draw(surface, dawn_mode)


def create_initial_fireflies(pond_rect):
    fireflies = []
    for _ in range(9):
        fireflies.append(GoldenFirefly(122, 235, radius_x=88, radius_y=64))
    for _ in range(11):
        fireflies.append(GoldenFirefly(pond_rect.centerx, pond_rect.top - 18, radius_x=118, radius_y=36))
    return fireflies


def create_mist_layers():
    return [
        LowMist(40, 326, 260, 26, 0.22, 28),
        LowMist(420, 340, 310, 24, -0.18, 26),
        LowMist(180, 412, 290, 28, 0.28, 24),
        LowMist(560, 468, 320, 26, -0.24, 22),
        LowMist(90, 540, 340, 30, 0.20, 26),
        LowMist(610, 566, 280, 24, -0.16, 22),
    ]


pond_rect = pygame.Rect(185, 365, 580, 225)
pavilion = TeaPavilion(102, 438)
lanterns = [
    StoneLantern(215, 355, scale=0.95),
    StoneLantern(735, 355, scale=0.95),
    StoneLantern(520, 628, scale=1.05),
]
koi_list = [
    KoiFish(475, 485, 165, 52, 0.007, KOI_PALETTES[0]),
    KoiFish(475, 485, 115, 36, -0.009, KOI_PALETTES[1]),
    KoiFish(475, 485, 195, 62, 0.005, KOI_PALETTES[2]),
]
ripples = []
petals = [SakuraPetal() for _ in range(36)]
steam_list = []
fireflies = create_initial_fireflies(pond_rect)
mist_layers = create_mist_layers()
rockets = []
fw_particles = []
water_glows = []
fireworks_auto = True
firework_timer = 45
fireflies_on = True
mist_on = True
dawn_mode = False
ripple_timer = 0
steam_timer = 0

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            clicked_lantern = next((lt for lt in lanterns if lt.get_rect().collidepoint(mx, my)), None)
            if pavilion.get_rect().collidepoint(mx, my):
                pavilion.toggle_or_flare()
                for _ in range(5):
                    steam_list.append(TeaSteam(pavilion.x + random.randint(-10, 10), pavilion.base_y - 34))
            elif clicked_lantern:
                clicked_lantern.flare()
                for ff in fireflies:
                    if math.hypot(ff.x - mx, ff.y - my) < 160:
                        ff.excite(110)
            elif pond_rect.collidepoint(mx, my):
                ripples.append(Ripple(mx, my, max_r=56))
            elif my < 250:
                rockets.append(FireworkRocket(mx, max(65, min(200, my))))
            else:
                for _ in range(8):
                    petals.append(SakuraPetal(mx + random.randint(-24, 24), my + random.randint(-24, 24)))
                for ff in fireflies:
                    if math.hypot(ff.x - mx, ff.y - my) < 120:
                        ff.excite(90)
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_a:
                rockets.append(FireworkRocket(random.randint(180, WIDTH - 140), random.randint(80, 185)))
            elif event.key == pygame.K_e:
                fireworks_auto = not fireworks_auto
            elif event.key == pygame.K_m:
                mist_on = not mist_on
            elif event.key == pygame.K_h:
                pavilion.toggle_or_flare()
                for _ in range(5):
                    steam_list.append(TeaSteam(pavilion.x + random.randint(-10, 10), pavilion.base_y - 34))
            elif event.key == pygame.K_f:
                for _ in range(6):
                    ax, ay = random.choice([(122, 235), (pond_rect.centerx, pond_rect.top - 18)])
                    fireflies.append(GoldenFirefly(ax, ay, radius_x=random.uniform(55, 115), radius_y=random.uniform(28, 62), excited=120))
                if len(fireflies) > 48:
                    fireflies = fireflies[-48:]
            elif event.key == pygame.K_b:
                fireflies_on = not fireflies_on
            elif event.key == pygame.K_l:
                for lt in lanterns:
                    lt.flare()
                for ff in fireflies:
                    ff.excite(80)
            elif event.key == pygame.K_k and len(koi_list) < 8:
                koi_list.append(
                    KoiFish(
                        pond_rect.centerx,
                        pond_rect.centery + 10,
                        random.uniform(95, 205),
                        random.uniform(32, 66),
                        random.choice([-0.008, 0.006, 0.009]),
                        random.choice(KOI_PALETTES),
                    )
                )
            elif event.key == pygame.K_p:
                for _ in range(24):
                    petals.append(SakuraPetal(random.randint(80, WIDTH - 40), random.randint(-50, 120)))
            elif event.key == pygame.K_n:
                dawn_mode = not dawn_mode
            elif event.key == pygame.K_r:
                pavilion.lit = True
                pavilion.boost = 0
                lanterns = [
                    StoneLantern(215, 355, scale=0.95),
                    StoneLantern(735, 355, scale=0.95),
                    StoneLantern(520, 628, scale=1.05),
                ]
                koi_list = koi_list[:3]
                fireflies = create_initial_fireflies(pond_rect)
                mist_layers = create_mist_layers()
                rockets.clear()
                fw_particles.clear()
                water_glows.clear()
                fireworks_auto = True
                fireflies_on = True
                mist_on = True
                ripples.clear()
                steam_list.clear()
                dawn_mode = False

    if fireworks_auto:
        firework_timer -= 1
        if firework_timer <= 0:
            firework_timer = random.randint(95, 165)
            rockets.append(FireworkRocket(random.randint(180, WIDTH - 140), random.randint(80, 185)))

    for rk in rockets[:]:
        rk.update(fw_particles, water_glows, pond_rect)
        if rk.exploded:
            rockets.remove(rk)
    for fp in fw_particles[:]:
        fp.update()
        if fp.life <= 0:
            fw_particles.remove(fp)
    for wg in water_glows[:]:
        wg.update()
        if wg.life <= 0:
            water_glows.remove(wg)

    ripple_timer += 1
    if ripple_timer >= 95:
        ripple_timer = 0
        ripples.append(Ripple(random.randint(pond_rect.left + 60, pond_rect.right - 60), random.randint(pond_rect.top + 45, pond_rect.bottom - 35)))

    steam_timer += 1
    if steam_timer >= 36 and pavilion.lit:
        steam_timer = 0
        steam_list.append(TeaSteam(pavilion.x + random.randint(-8, 8), pavilion.base_y - 34))

    pavilion.update()
    for lt in lanterns:
        lt.update()
    for koi in koi_list:
        koi.update()
    for ff in fireflies:
        ff.update()
    if mist_on:
        for ml in mist_layers:
            ml.update()
    for rp in ripples[:]:
        rp.update()
        if rp.alpha <= 0:
            ripples.remove(rp)
    for st in steam_list[:]:
        st.update()
        if st.life <= 0:
            steam_list.remove(st)
    for pt in petals:
        pt.update()

    ticks = pygame.time.get_ticks()
    draw_scene(
        screen,
        pavilion,
        lanterns,
        koi_list,
        ripples,
        petals,
        steam_list,
        fireflies,
        fireflies_on,
        mist_layers,
        mist_on,
        rockets,
        fw_particles,
        water_glows,
        dawn_mode,
        ticks,
    )

    mode_str = "Aube brumeuse" if dawn_mode else "Nuit étoilée"
    fw_str = "AUTO" if fireworks_auto else "MANUEL"
    title = font_title.render("VOXEL ZEN GARDEN NOCTURNE — REFLETS DE FEUX D'ARTIFICE", True, TEXT_COLOR)
    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 14))

    stats = font_small.render(f"Feux d'artifice : {fw_str} | Brumes : {'ON' if mist_on else 'OFF'} | Ambiance : {mode_str}", True, GOLD)
    screen.blit(stats, (40, 44))

    inst = font_small.render("A : Lancer | E : Auto | CLIC ciel : Viser | M : Brumes | H : Pavillon | N : Aube/Nuit | R : Reset", True, GRAY)
    screen.blit(inst, (WIDTH - inst.get_width() - 40, 44))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()