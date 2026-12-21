import math
import random
import pygame
from config import SCREEN_W, SCREEN_H, GROUND_Y


class Arena2D:
    """
    Hệ thống đấu trường 2D tự nhiên đa lớp (Parallax + Thời tiết + Ánh sáng).
    Mỗi màn có bầu trời, núi non, kiến trúc, mặt sàn và hạt môi trường riêng.
    """

    def __init__(self, assets=None):
        self.assets = assets
        self.time = 0.0
        self.theme = "bamboo_dawn"
        self.bg_name = "bg_c1_1.png"
        self.particles = []
        self.sky_cache = {}
        self._init_particles("bamboo_dawn")

    def set_background(self, bg_name):
        if bg_name:
            self.bg_name = bg_name

    def set_theme(self, theme, bg_name=None):
        if bg_name:
            self.bg_name = bg_name
        if self.theme != theme or not self.particles:
            self.theme = theme
            self._init_particles(theme)

    def _init_particles(self, theme):
        self.particles = []
        count = 45 if theme == "rain_dojo" else 30
        for _ in range(count):
            self.particles.append({
                "x": random.uniform(0, SCREEN_W),
                "y": random.uniform(0, GROUND_Y),
                "vx": random.uniform(-25, 25),
                "vy": random.uniform(25, 70),
                "size": random.uniform(2.5, 5.5),
                "phase": random.uniform(0, math.tau),
            })

    def _get_sky_surface(self, top_col, mid_col, bot_col):
        key = (top_col, mid_col, bot_col)
        if key in self.sky_cache:
            return self.sky_cache[key]
        surf = pygame.Surface((SCREEN_W, GROUND_Y))
        half = int(GROUND_Y * 0.55)
        for y in range(GROUND_Y):
            if y < half:
                t = y / max(1, half)
                c = tuple(int(top_col[i] + (mid_col[i] - top_col[i]) * t) for i in range(3))
            else:
                t = (y - half) / max(1, GROUND_Y - half)
                c = tuple(int(mid_col[i] + (bot_col[i] - mid_col[i]) * t) for i in range(3))
            pygame.draw.line(surf, c, (0, y), (SCREEN_W, y))
        self.sky_cache[key] = surf
        return surf

    def update(self, dt):
        self.time += dt
        for p in self.particles:
            if self.theme == "rain_dojo":
                p["x"] -= 120 * dt
                p["y"] += 520 * dt
                if p["y"] > GROUND_Y:
                    p["y"] = random.uniform(-40, 0)
                    p["x"] = random.uniform(0, SCREEN_W + 120)
            elif self.theme == "blood_moon":
                p["x"] += (math.sin(self.time * 2.0 + p["phase"]) * 22) * dt
                p["y"] -= p["vy"] * 0.75 * dt
                if p["y"] < 0:
                    p["y"] = GROUND_Y - 4
                    p["x"] = random.uniform(0, SCREEN_W)
            elif self.theme == "snow_peak":
                p["x"] += (math.sin(self.time * 1.5 + p["phase"]) * 28 - 14) * dt
                p["y"] += p["vy"] * 0.85 * dt
                if p["y"] > GROUND_Y:
                    p["y"] = -8
                    p["x"] = random.uniform(0, SCREEN_W)
            else:
                # Lá trúc / cánh hoa anh đào bay lượn tự nhiên
                p["x"] += (math.sin(self.time * 1.8 + p["phase"]) * 35 - 18) * dt
                p["y"] += p["vy"] * 0.65 * dt
                if p["y"] > GROUND_Y:
                    p["y"] = -10
                    p["x"] = random.uniform(0, SCREEN_W + 60)
                if p["x"] < -20:
                    p["x"] = SCREEN_W + 10

    def _draw_glow_circle(self, surf, cx, cy, radius, core_col, glow_col):
        glow_surf = pygame.Surface((radius * 4, radius * 4), pygame.SRCALPHA)
        for i in range(4, 0, -1):
            r = int(radius * (0.9 + i * 0.28))
            alpha = int(32 / i)
            pygame.draw.circle(glow_surf, (*glow_col, alpha), (radius * 2, radius * 2), r)
        pygame.draw.circle(glow_surf, (*core_col, 240), (radius * 2, radius * 2), radius)
        surf.blit(glow_surf, (cx - radius * 2, cy - radius * 2))

    def _draw_mountains(self, surf, px, col_far, col_near):
        pts_far = [(0, GROUND_Y)]
        for i in range(0, SCREEN_W + 80, 80):
            h = 165 + int(math.sin(i * 0.008 + 1.2) * 55 + math.cos(i * 0.015) * 28)
            pts_far.append((i - int(px * 0.15), GROUND_Y - h))
        pts_far.append((SCREEN_W, GROUND_Y))
        pygame.draw.polygon(surf, col_far, pts_far)

        pts_near = [(0, GROUND_Y)]
        for i in range(0, SCREEN_W + 70, 70):
            h = 105 + int(math.sin(i * 0.012 + 3.1) * 40 + math.cos(i * 0.02) * 22)
            pts_near.append((i - int(px * 0.3), GROUND_Y - h))
        pts_near.append((SCREEN_W, GROUND_Y))
        pygame.draw.polygon(surf, col_near, pts_near)

    def _draw_lantern(self, surf, x, y, color=(239, 68, 68)):
        sway = int(math.sin(self.time * 2.4 + x * 0.05) * 4)
        pygame.draw.line(surf, (40, 32, 30), (x, y - 24), (x + sway, y), 2)
        glow = pygame.Surface((64, 64), pygame.SRCALPHA)
        pygame.draw.circle(glow, (*color, 45), (32, 32), 26)
        surf.blit(glow, (x + sway - 32, y - 16))
        pygame.draw.ellipse(surf, color, (x + sway - 9, y, 18, 24))
        pygame.draw.ellipse(surf, (254, 240, 138), (x + sway - 4, y + 6, 8, 12))
        pygame.draw.line(surf, (245, 158, 11), (x + sway, y + 24), (x + sway, y + 32), 2)

    def draw(self, surf, center_x=SCREEN_W * 0.5, ox=0, oy=0):
        px = (center_x - SCREEN_W * 0.5) * 0.12
        used_image_bg = False

        if self.assets and self.bg_name in self.assets.backgrounds:
            bg_img = self.assets.backgrounds[self.bg_name]
            bw, _ = bg_img.get_size()
            max_offset = max(0, bw - SCREEN_W)
            norm = (center_x - SCREEN_W * 0.5) / (SCREEN_W * 0.5)
            offset_x = int(max(0, min(max_offset, max_offset * 0.5 + norm * max_offset * 0.35)))
            surf.blit(bg_img, (-offset_x + int(ox * 0.35), int(oy * 0.35)))
            used_image_bg = True

        if used_image_bg:
            pass
        elif self.theme == "bamboo_dawn":
            surf.blit(self._get_sky_surface((45, 86, 110), (132, 184, 178), (225, 236, 214)), (0, 0))
            self._draw_glow_circle(surf, int(720 - px * 0.2), 118, 44, (255, 248, 214), (253, 224, 71))
            self._draw_mountains(surf, px, (82, 128, 118), (52, 95, 84))
            # Rừng trúc tự nhiên hai bên
            for bx in [55, 92, 140, 810, 858, 905]:
                rx = int(bx - px * 0.55)
                pygame.draw.line(surf, (32, 74, 52), (rx, 45), (rx + 4, GROUND_Y), 8)
                for ny in range(70, GROUND_Y, 48):
                    pygame.draw.line(surf, (74, 135, 92), (rx - 4, ny), (rx + 6, ny), 2)
            # Sàn đá rêu phong
            pygame.draw.rect(surf, (62, 78, 66), (0, GROUND_Y, SCREEN_W, SCREEN_H - GROUND_Y))
            pygame.draw.rect(surf, (108, 142, 102), (0, GROUND_Y, SCREEN_W, 7))
            for sx in range(0, SCREEN_W, 96):
                pygame.draw.line(surf, (46, 60, 50), (sx, GROUND_Y + 7), (sx - 24, SCREEN_H), 2)

        elif self.theme == "sakura_sunset":
            surf.blit(self._get_sky_surface((76, 38, 82), (206, 92, 92), (251, 186, 118)), (0, 0))
            self._draw_glow_circle(surf, int(SCREEN_W // 2 - px * 0.15), 240, 68, (255, 236, 179), (249, 115, 22))
            self._draw_mountains(surf, px, (110, 58, 86), (74, 38, 62))
            # Mặt hồ phản chiếu ánh hoàng hôn
            pygame.draw.rect(surf, (68, 42, 72), (0, GROUND_Y - 46, SCREEN_W, 46))
            for wy in range(GROUND_Y - 38, GROUND_Y, 9):
                w_off = int(math.sin(self.time * 2.5 + wy) * 18)
                pygame.draw.line(surf, (251, 165, 110), (380 + w_off, wy), (580 + w_off, wy), 2)
            # Cành hoa anh đào hai góc
            for cx, dir_x in [(0, 1), (SCREEN_W, -1)]:
                pygame.draw.line(surf, (58, 32, 36), (cx, 95), (cx + dir_x * 165, 140), 10)
                for k in range(5):
                    bx = cx + dir_x * (35 + k * 30)
                    by = 105 + k * 8 + int(math.sin(k) * 10)
                    pygame.draw.circle(surf, (244, 114, 182), (bx, by), 22)
                    pygame.draw.circle(surf, (251, 207, 232), (bx - 5, by - 4), 14)
            # Cầu đá cổ
            pygame.draw.rect(surf, (86, 72, 78), (0, GROUND_Y, SCREEN_W, SCREEN_H - GROUND_Y))
            pygame.draw.rect(surf, (148, 122, 126), (0, GROUND_Y, SCREEN_W, 8))
            for px_post in range(40, SCREEN_W, 180):
                pygame.draw.rect(surf, (72, 58, 64), (px_post - int(px * 0.4), GROUND_Y - 38, 14, 38))
                pygame.draw.rect(surf, (130, 108, 114), (px_post - 4 - int(px * 0.4), GROUND_Y - 42, 22, 6))

        elif self.theme == "rain_dojo":
            surf.blit(self._get_sky_surface((14, 20, 42), (28, 42, 74), (56, 78, 110)), (0, 0))
            self._draw_glow_circle(surf, int(210 - px * 0.2), 105, 36, (226, 232, 240), (148, 163, 184))
            self._draw_mountains(surf, px, (24, 34, 58), (16, 24, 42))
            # Mái hiên võ đường + đèn lồng đỏ
            pygame.draw.rect(surf, (38, 24, 22), (0, 0, SCREEN_W, 38))
            pygame.draw.line(surf, (180, 83, 9), (0, 38), (SCREEN_W, 38), 3)
            for lx in [150, 480, 810]:
                self._draw_lantern(surf, lx - int(px * 0.35), 62)
            # Sàn gỗ võ đường ướt phản chiếu
            pygame.draw.rect(surf, (58, 36, 26), (0, GROUND_Y, SCREEN_W, SCREEN_H - GROUND_Y))
            pygame.draw.rect(surf, (112, 74, 52), (0, GROUND_Y, SCREEN_W, 6))
            for gx in range(0, SCREEN_W, 64):
                pygame.draw.line(surf, (42, 25, 18), (gx, GROUND_Y + 6), (gx, SCREEN_H), 2)

        elif self.theme == "snow_peak":
            surf.blit(self._get_sky_surface((15, 32, 68), (42, 92, 134), (176, 218, 238)), (0, 0))
            # Cực quang nhẹ
            aur = pygame.Surface((SCREEN_W, 180), pygame.SRCALPHA)
            pts = [(x, int(75 + math.sin(x * 0.015 + self.time * 0.9) * 26)) for x in range(0, SCREEN_W + 40, 40)]
            if len(pts) > 1:
                pygame.draw.lines(aur, (52, 211, 153, 55), False, pts, 26)
                pygame.draw.lines(aur, (34, 211, 238, 45), False, pts, 12)
            surf.blit(aur, (0, 30))
            self._draw_mountains(surf, px, (118, 156, 188), (195, 222, 240))
            # Mặt tuyết trắng
            pygame.draw.rect(surf, (205, 224, 238), (0, GROUND_Y, SCREEN_W, SCREEN_H - GROUND_Y))
            pygame.draw.rect(surf, (240, 248, 255), (0, GROUND_Y, SCREEN_W, 10))

        else:
            # blood_moon (Màn 5 Trùm cuối)
            surf.blit(self._get_sky_surface((18, 6, 16), (72, 14, 28), (138, 28, 36)), (0, 0))
            self._draw_glow_circle(surf, int(SCREEN_W // 2 - px * 0.15), 165, 76, (254, 202, 202), (220, 38, 38))
            self._draw_mountains(surf, px, (48, 14, 26), (28, 10, 20))
            # Cổng đá cổ đổ nát hai bên
            for cx in [125, 835]:
                rx = int(cx - px * 0.45)
                pygame.draw.rect(surf, (32, 18, 28), (rx - 22, 150, 44, GROUND_Y - 150))
                pygame.draw.rect(surf, (168, 85, 247), (rx - 6, 200, 12, 180), 1)
            # Sàn đá hắc diện thạch
            pygame.draw.rect(surf, (24, 16, 28), (0, GROUND_Y, SCREEN_W, SCREEN_H - GROUND_Y))
            pygame.draw.rect(surf, (192, 132, 252), (0, GROUND_Y, SCREEN_W, 5))

        # Sương mù chân trời tự nhiên
        mist = pygame.Surface((SCREEN_W, 44), pygame.SRCALPHA)
        mist_col = (240, 248, 255, 36) if self.theme != "blood_moon" else (220, 60, 80, 28)
        mist.fill(mist_col)
        surf.blit(mist, (0, GROUND_Y - 44))

        # Vẽ hạt môi trường (lá, hoa, mưa, tuyết, tàn lửa)
        if self.theme == "rain_dojo" and used_image_bg:
            # Màn 3 đánh trong võ đường: chỉ vẽ mưa rơi ở khoảng sân vườn ngoài cửa mở, không rơi trong nhà
            prev_clip = surf.get_clip()
            surf.set_clip(pygame.Rect(295, 165, 575, 212))
            for p in self.particles:
                px_p, py_p = int(p["x"] + ox * 0.4), int(p["y"] + oy * 0.4)
                pygame.draw.line(surf, (186, 230, 253), (px_p, py_p), (px_p - 4, py_p + 14), 1)
            surf.set_clip(prev_clip)
            return

        for p in self.particles:
            px_p, py_p = int(p["x"] + ox * 0.4), int(p["y"] + oy * 0.4)
            if self.theme == "rain_dojo":
                pygame.draw.line(surf, (186, 230, 253), (px_p, py_p), (px_p - 4, py_p + 14), 1)
            elif self.theme == "sakura_sunset":
                pygame.draw.ellipse(surf, (251, 182, 206), (px_p, py_p, int(p["size"] * 1.6), int(p["size"])))
            elif self.theme == "bamboo_dawn":
                pygame.draw.ellipse(surf, (134, 239, 172), (px_p, py_p, int(p["size"] * 1.8), int(p["size"] * 0.9)))
            elif self.theme == "snow_peak":
                pygame.draw.circle(surf, (248, 250, 252), (px_p, py_p), max(2, int(p["size"] * 0.7)))
            else:
                pygame.draw.circle(surf, (251, 146, 60), (px_p, py_p), max(2, int(p["size"] * 0.65)))
