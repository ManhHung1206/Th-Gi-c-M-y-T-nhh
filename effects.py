import os
import math
import random
import pygame


class Particle:
    def __init__(self, x, y, vx, vy, color, size, life, gravity=450):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.size = size
        self.life = life
        self.max_life = life
        self.gravity = gravity

    def update(self, dt):
        self.life -= dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vy += self.gravity * dt

    def draw(self, surf, ox=0, oy=0):
        if self.life <= 0:
            return
        alpha = max(0, min(255, int(255 * (self.life / self.max_life))))
        s = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        s.fill((*self.color[:3], alpha))
        surf.blit(s, (int(self.x + ox), int(self.y + oy)))


class ShockwaveRing:
    def __init__(self, x, y, color, max_radius=95, duration=0.28):
        self.x = x
        self.y = y
        self.color = color
        self.max_radius = max_radius
        self.duration = duration
        self.life = duration

    def update(self, dt):
        self.life -= dt

    def draw(self, surf, ox=0, oy=0):
        if self.life <= 0:
            return
        prog = 1.0 - (self.life / self.duration)
        r = max(4, int(self.max_radius * prog))
        alpha = max(0, min(220, int(220 * (self.life / self.duration))))
        s = pygame.Surface((r * 2 + 4, r * 2 + 4), pygame.SRCALPHA)
        pygame.draw.circle(s, (*self.color[:3], alpha), (r + 2, r + 2), r, 4)
        surf.blit(s, (int(self.x - r + ox), int(self.y - r + oy)))


class SkillVisual:
    """Hiệu ứng tuyệt kỹ điện ảnh phong cách Shadow Fight 4 (VFX thực tế + Shadow Realm)."""

    def __init__(self, style, x, y, facing, color, is_ultimate=False, vfx_surf=None):
        self.style = style
        self.x = float(x)
        self.y = float(y)
        self.facing = facing
        self.color = color
        self.is_ultimate = is_ultimate
        self.vfx_surf = vfx_surf
        self.duration = 0.78 if is_ultimate else 0.56
        self.life = self.duration

    def update(self, dt):
        self.life -= dt

    def draw(self, surf, ox=0, oy=0):
        if self.life <= 0:
            return
        w, h = surf.get_size()
        t = 1.0 - (self.life / self.duration)
        fade_in = min(1.0, t / 0.14)
        fade_out = 1.0 if t < 0.68 else max(0.0, (1.0 - t) / 0.32)
        env = fade_in * fade_out
        alpha = max(0, min(255, int(255 * env)))
        sc = 1.22 if self.is_ultimate else 0.96
        f = self.facing
        cx = int(self.x + ox)
        cy = int(self.y + oy)

        # 1. Shadow Realm atmospheric dim + cinematic widescreen letterbox bars
        dim_alpha = int((135 if self.is_ultimate else 85) * env)
        if dim_alpha > 4:
            dim = pygame.Surface((w, h), pygame.SRCALPHA)
            dim.fill((6, 5, 18, dim_alpha))
            surf.blit(dim, (0, 0))

        if self.is_ultimate:
            bar_h = int(34 * min(1.0, t / 0.12) * fade_out)
            if bar_h > 1:
                pygame.draw.rect(surf, (4, 4, 10), (0, 0, w, bar_h))
                pygame.draw.rect(surf, (4, 4, 10), (0, h - bar_h, w, bar_h))

        # 2. Shadow Aura ring & ground shockwave
        aura_r = int((56 + 22 * math.sin(t * 14)) * sc)
        aura_s = pygame.Surface((aura_r * 2 + 8, aura_r * 2 + 8), pygame.SRCALPHA)
        pygame.draw.circle(aura_s, (10, 6, 20, int(110 * env)), (aura_r + 4, aura_r + 4), aura_r)
        pygame.draw.circle(aura_s, (*self.color[:3], int(190 * env)), (aura_r + 4, aura_r + 4), aura_r, 3)
        surf.blit(aura_s, (cx - aura_r - 4, cy - 78 - aura_r - 4))

        gw = int((90 + 180 * t) * sc)
        gh = int(22 * sc)
        g_s = pygame.Surface((gw * 2 + 6, gh * 2 + 6), pygame.SRCALPHA)
        pygame.draw.ellipse(g_s, (*self.color[:3], int(150 * env)), (3, 3, gw * 2, gh * 2), 3)
        surf.blit(g_s, (cx + int(f * 65 * sc) - gw - 3, cy - gh - 3))

        # 2b. Unique Character Cinematic Signature Layer
        if self.style == "katana_slash" and t < 0.24:
            # Akira Judgement Cut: Khoảnh khắc màn hình tối đen + đường kiếm cắt không gian
            blk = pygame.Surface((w, h), pygame.SRCALPHA)
            blk.fill((4, 2, 8, int(215 * (1.0 - t / 0.24))))
            surf.blit(blk, (0, 0))
            for k in range(5):
                y1 = int(h * (0.18 + k * 0.16))
                y2 = int(h * (0.82 - k * 0.14))
                pygame.draw.line(surf, (255, 255, 255), (0, y1), (w, y2), 3)
                pygame.draw.line(surf, (239, 68, 68), (0, y1 + 2), (w, y2 + 2), 2)
        elif self.style == "dragon_wave":
            # Kaito: Tia sét xanh lam giật quanh thân rồng
            for k in range(4):
                lx = cx + int(f * (40 + k * 95) * sc)
                ly = cy - 90 + ((k * 37 + int(t * 90)) % 70 - 35)
                pts = [(cx + int(f * 30), cy - 88), (lx, ly), (lx + int(f * 65), ly + ((k % 2) * 30 - 15))]
                pygame.draw.lines(surf, (125, 211, 252), False, pts, 2)
        elif self.style == "wind_vortex":
            # Lâm Phong: Vệt gió xoáy + lá trúc bay ngang
            for k in range(8):
                ang = t * 14 + k * 0.8
                rx = cx + int(f * (100 + 115 * t) * sc + math.cos(ang) * (70 + k * 10))
                ry = cy - 30 - k * 20 + int(math.sin(ang) * 14)
                pygame.draw.line(surf, (110, 231, 183), (rx - 18, ry), (rx + 18, ry - 4), 2)
        elif self.style == "tiger_claw":
            # Hắc Hổ: Vết cào xé ngang màn hình rực cam
            if 0.12 < t < 0.65:
                for k in (-1, 0, 1):
                    p1 = (cx + int(f * 40), cy - 140 + k * 28)
                    p2 = (cx + int(f * 270 * min(1.0, t * 2.2)), cy - 35 + k * 28)
                    pygame.draw.line(surf, (251, 146, 60), p1, p2, 6)
                    pygame.draw.line(surf, (254, 240, 138), p1, p2, 2)
        elif self.style == "ice_spikes":
            # Băng Long: Viền màn hình đóng băng trắng xanh
            ice_border = pygame.Surface((w, h), pygame.SRCALPHA)
            pygame.draw.rect(ice_border, (165, 243, 252, int(95 * env)), (0, 0, w, h), 14)
            surf.blit(ice_border, (0, 0))
        else:
            # Kurogane: Tia sét tử thần đánh thẳng từ trời xuống hố đen
            if 0.15 < t < 0.72:
                tx = cx + int(f * 135 * sc)
                pts = [(tx, 0), (tx - 16, 120), (tx + 14, 230), (tx, cy - 90)]
                pygame.draw.lines(surf, (216, 180, 254), False, pts, 5)
                pygame.draw.lines(surf, (255, 255, 255), False, pts, 2)

        # 3. Movie-realistic VFX sprite compositing (if available)
        if self.vfx_surf is not None:
            ease = 1.0 - (1.0 - min(1.0, t / 0.45)) ** 3
            if self.style in ("dragon_wave", "tiger_claw"):
                # Projectile surge forward
                vx = cx + int(f * (85 + 175 * t) * sc)
                vy = cy - int(96 * sc)
                vw = int(420 * sc * (0.78 + 0.32 * ease))
                vh = int(236 * sc * (0.78 + 0.32 * ease))
            elif self.style == "ice_spikes":
                # Erupting upward from ground
                vx = cx + int(f * 145 * sc)
                vy = cy - int(95 * sc * ease)
                vw = int(400 * sc * (0.8 + 0.25 * ease))
                vh = int(225 * sc * (0.45 + 0.6 * ease))
            elif self.style == "wind_vortex":
                # Spiraling tempest advancing
                vx = cx + int(f * (105 + 115 * t) * sc)
                vy = cy - int(110 * sc)
                vw = int(380 * sc * (0.75 + 0.35 * ease))
                vh = int(250 * sc * (0.75 + 0.35 * ease))
            elif self.style == "katana_slash":
                # Dimension cuts flashing over target
                vx = cx + int(f * 135 * sc)
                vy = cy - int(92 * sc)
                vw = int(420 * sc * (0.65 + 0.45 * ease))
                vh = int(236 * sc * (0.65 + 0.45 * ease))
            else:
                # Kurogane Abyssal Singularity
                vx = cx + int(f * (115 + 75 * t) * sc)
                vy = cy - int(105 * sc)
                vw = int(440 * sc * (0.72 + 0.35 * ease))
                vh = int(248 * sc * (0.72 + 0.35 * ease))

            spr = pygame.transform.smoothscale(self.vfx_surf, (max(8, vw), max(8, vh)))
            if f == -1:
                spr = pygame.transform.flip(spr, True, False)
            spr = spr.copy()
            spr.set_alpha(alpha)
            surf.blit(spr, (vx - vw // 2, vy - vh // 2))

            # Additive glow pass for cinematic bloom
            glow = spr.copy()
            glow.set_alpha(int(alpha * 0.48))
            surf.blit(glow, (vx - vw // 2, vy - vh // 2), special_flags=pygame.BLEND_RGBA_ADD)

            # Anamorphic horizontal lens flare at peak
            if 0.12 < t < 0.65:
                fl_w = int(360 * sc * env)
                fl_s = pygame.Surface((fl_w, 8), pygame.SRCALPHA)
                pygame.draw.ellipse(fl_s, (*self.color[:3], int(140 * env)), (0, 0, fl_w, 8))
                pygame.draw.ellipse(fl_s, (255, 255, 255, int(180 * env)), (fl_w // 4, 2, fl_w // 2, 4))
                surf.blit(fl_s, (vx - fl_w // 2, vy - 4), special_flags=pygame.BLEND_RGBA_ADD)
            return

        # Fallback procedural drawing if vfx_surf is None
        layer = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.circle(layer, (*self.color[:3], alpha), (cx + int(f * 110 * sc), cy - 82), int(48 * sc), 5)
        surf.blit(layer, (0, 0))


class UltimateCutin:
    """Hiệu ứng Cut-in Tuyệt Chiêu Cuối: nền tối + tia tốc độ + chân dung lớn + chữ TUYỆT CHIÊU CUỐI!!"""

    def __init__(self, portrait, skill_name, color, facing=1, duration=0.82, headline_text=None):
        self.portrait = portrait
        self.skill_name = skill_name
        self.color = color
        self.facing = facing
        self.headline_text = headline_text or "TUYỆT CHIÊU CUỐI!!"
        self.duration = duration
        self.life = duration
        self.title_font = None
        self.sub_font = None

    def update(self, dt):
        self.life -= dt

    def draw(self, surf, fallback_font, ox=0, oy=0):
        if self.life <= 0:
            return
        w, h = surf.get_size()
        t = 1.0 - (self.life / self.duration)
        fade = 1.0 if t < 0.72 else max(0.0, (1.0 - t) / 0.28)

        # Nền tối điện ảnh
        dark = pygame.Surface((w, h), pygame.SRCALPHA)
        dark.fill((10, 6, 20, int(175 * fade)))
        surf.blit(dark, (0, 0))

        # Tia tốc độ phóng từ tâm
        cx, cy = w // 2, h // 2
        rays = pygame.Surface((w, h), pygame.SRCALPHA)
        for i in range(28):
            ang = i * (math.tau / 28) + t * 0.6
            r1 = 70 + (i % 3) * 35
            r2 = max(w, h)
            p1 = (cx + int(math.cos(ang) * r1), cy + int(math.sin(ang) * r1))
            p2 = (cx + int(math.cos(ang) * r2), cy + int(math.sin(ang) * r2))
            pygame.draw.line(rays, (*self.color[:3], int(115 * fade)), p1, p2, 2 if i % 2 == 0 else 1)
        surf.blit(rays, (0, 0))

        # Bố cục điện ảnh không khung vuông: Thanh đen 2.39:1 + hào quang tròn + dải lụa ánh sáng mờ
        bar_h = int(38 * min(1.0, t / 0.14) * fade)
        p_size = 380
        text_cx = int(w * 0.65) if self.facing == 1 else int(w * 0.35)
        port_cx = int(w * 0.22) if self.facing == 1 else int(w * 0.78)

        # Hào quang tròn mềm sau lưng nhân vật (không bao giờ có viền vuông)
        glow_r = 195
        glow_s = pygame.Surface((glow_r * 2, glow_r * 2), pygame.SRCALPHA)
        for ring_i in range(6):
            rr = int(glow_r * (1.0 - ring_i * 0.13))
            ra = int((18 + ring_i * 12) * fade)
            pygame.draw.circle(glow_s, (*self.color[:3], ra), (glow_r, glow_r), rr)
        surf.blit(glow_s, (port_cx - glow_r, h - p_size // 2 - glow_r - bar_h + 20))

        # Chân dung tách nền mượt ở đáy màn hình
        if self.portrait is not None:
            slide = min(1.0, t / 0.22)
            ease = 1.0 - (1.0 - slide) ** 3
            p_img = pygame.transform.smoothscale(self.portrait, (p_size, p_size))
            if self.facing == -1:
                p_img = pygame.transform.flip(p_img, True, False)
            p_img = p_img.copy()
            p_img.set_alpha(int(248 * fade))
            target_x = port_cx - p_size // 2
            start_x = -p_size if self.facing == 1 else w
            px = int(start_x + (target_x - start_x) * ease)
            py = h - p_size - bar_h + 18
            surf.blit(p_img, (px + ox // 2, py + oy // 2))

        # Dải ánh sáng điện ảnh mờ dần sang 2 bên (không đóng khung hộp chữ nhật)
        ty = h // 2 - 44
        band_h = 112
        band = pygame.Surface((w, band_h), pygame.SRCALPHA)
        for bx_i in range(0, w, 6):
            dist = abs(bx_i - text_cx) / (w * 0.48)
            a_col = max(0, int(145 * fade * max(0.0, 1.0 - dist * dist)))
            if a_col > 0:
                pygame.draw.rect(band, (8, 5, 18, a_col), (bx_i, 0, 6, band_h))
        surf.blit(band, (0, ty - 16))

        # Tia lóe sáng ngang (Anamorphic Lens Flare)
        flare_w = int(w * 0.72 * fade)
        if flare_w > 20:
            fl = pygame.Surface((flare_w, 6), pygame.SRCALPHA)
            pygame.draw.ellipse(fl, (*self.color[:3], int(150 * fade)), (0, 0, flare_w, 6))
            pygame.draw.ellipse(fl, (255, 255, 255, int(200 * fade)), (flare_w // 4, 2, flare_w // 2, 2))
            surf.blit(fl, (text_cx - flare_w // 2, ty + 38), special_flags=pygame.BLEND_RGBA_ADD)

        if self.title_font is None:
            self.title_font = pygame.font.SysFont("arial", 36, bold=True)
            self.sub_font = pygame.font.SysFont("arial", 16, bold=True)
            try:
                from config import ASSETS_DIR
                bpath = os.path.join(ASSETS_DIR, "fonts", "NotoSans-Bold.ttf")
                if os.path.exists(bpath):
                    self.title_font = pygame.font.Font(bpath, 36)
                    self.sub_font = pygame.font.Font(bpath, 16)
            except Exception:
                pass

        main_txt = self.headline_text
        title_surf = self.title_font.render(main_txt, True, (253, 224, 71))
        max_tw = int(w * 0.56)
        if title_surf.get_width() > max_tw:
            sc_f = max_tw / title_surf.get_width()
            title_surf = pygame.transform.smoothscale(title_surf, (max_tw, max(16, int(title_surf.get_height() * sc_f))))
        shadow_surf = self.title_font.render(main_txt, True, (10, 4, 4))
        if shadow_surf.get_width() > max_tw:
            shadow_surf = pygame.transform.smoothscale(shadow_surf, title_surf.get_size())

        title_surf.set_alpha(int(255 * fade))
        shadow_surf.set_alpha(int(240 * fade))
        tx = text_cx - title_surf.get_width() // 2
        surf.blit(shadow_surf, (tx + 3, ty + 3))
        surf.blit(title_surf, (tx, ty))

        badge_txt = self.skill_name.upper()
        b_img = self.sub_font.render(badge_txt, True, (255, 255, 255))
        bw = b_img.get_width() + 34
        bh = b_img.get_height() + 12
        bx = text_cx - bw // 2
        by = ty + title_surf.get_height() + 14
        pill = pygame.Surface((bw, bh), pygame.SRCALPHA)
        pygame.draw.rect(pill, (*self.color[:3], int(215 * fade)), (0, 0, bw, bh), border_radius=bh // 2)
        pygame.draw.rect(pill, (255, 255, 255, int(190 * fade)), (0, 0, bw, bh), 2, border_radius=bh // 2)
        b_img.set_alpha(int(255 * fade))
        pill.blit(b_img, (17, 6))
        surf.blit(pill, (bx, by))

        # Thanh điện ảnh 2.39:1 trên và dưới
        if bar_h > 1:
            pygame.draw.rect(surf, (4, 4, 10), (0, 0, w, bar_h))
            pygame.draw.rect(surf, (4, 4, 10), (0, h - bar_h, w, bar_h))


class SpeechBubble:
    """Bong bóng thoại biểu cảm (Khịa / Tức giận / Tung Skill) trên đầu nhân vật."""

    def __init__(self, x, y, text, color, is_rage=False, duration=2.0):
        self.x = float(x)
        self.y = float(y)
        self.text = text
        self.color = (239, 68, 68) if is_rage else color
        self.is_rage = is_rage
        self.duration = duration
        self.life = duration

    def update(self, dt):
        self.life -= dt

    def draw(self, surf, font, ox=0, oy=0):
        if self.life <= 0:
            return
        t = 1.0 - (self.life / self.duration)
        fade = 1.0 if t < 0.78 else max(0.0, (1.0 - t) / 0.22)
        pop = min(1.0, t / 0.12)
        txt_s = font.render(self.text, True, (255, 245, 245) if self.is_rage else (248, 250, 252))
        pad_x, pad_y = 14, 8
        bw = txt_s.get_width() + pad_x * 2
        bh = txt_s.get_height() + pad_y * 2
        w_s, _ = surf.get_size()
        bx = max(12, min(w_s - bw - 12, int(self.x + ox - bw // 2)))
        by = max(56, int(self.y + oy - bh - 12 * pop))

        bub = pygame.Surface((bw, bh + 10), pygame.SRCALPHA)
        bg_col = (55, 10, 18, int(230 * fade)) if self.is_rage else (12, 16, 32, int(225 * fade))
        pygame.draw.rect(bub, bg_col, (0, 0, bw, bh), border_radius=12)
        pygame.draw.rect(bub, (*self.color[:3], int(245 * fade)), (0, 0, bw, bh), 2, border_radius=12)
        # Đuôi bong bóng chỉ xuống nhân vật
        tx = max(14, min(bw - 14, int(self.x + ox - bx)))
        pygame.draw.polygon(bub, bg_col, [(tx - 6, bh - 1), (tx + 6, bh - 1), (tx, bh + 9)])
        pygame.draw.line(bub, (*self.color[:3], int(245 * fade)), (tx - 6, bh), (tx, bh + 9), 2)
        pygame.draw.line(bub, (*self.color[:3], int(245 * fade)), (tx + 6, bh), (tx, bh + 9), 2)

        txt_s.set_alpha(int(255 * fade))
        bub.blit(txt_s, (pad_x, pad_y))
        surf.blit(bub, (bx, by))


class FloatingText:
    def __init__(self, x, y, text, color):
        self.x = x
        self.y = y
        self.text = text
        self.color = color
        self.life = 0.85

    def update(self, dt):
        self.life -= dt
        self.y -= 52 * dt

    def draw(self, surf, font, ox=0, oy=0):
        if self.life <= 0:
            return
        img = font.render(self.text, True, self.color)
        surf.blit(img, (int(self.x + ox - img.get_width() // 2), int(self.y + oy)))


class EffectsManager:
    def __init__(self):
        self.particles = []
        self.rings = []
        self.skills = []
        self.cutins = []
        self.texts = []
        self.speeches = []
        self.shake_timer = 0.0
        self.shake_intensity = 0
        self.hit_stop = 0.0
        self.flash_alpha = 0
        self.flash_color = (255, 255, 255)

    def clear(self):
        self.particles.clear()
        self.rings.clear()
        self.skills.clear()
        self.cutins.clear()
        self.texts.clear()
        self.speeches.clear()
        self.shake_timer = 0.0
        self.shake_intensity = 0
        self.hit_stop = 0.0
        self.flash_alpha = 0

    def spawn_hit_sparks(self, x, y, color, count=18):
        for _ in range(count):
            vx = random.uniform(-280, 280)
            vy = random.uniform(-300, 80)
            size = random.choice([4, 6, 8, 10])
            life = random.uniform(0.22, 0.5)
            self.particles.append(Particle(x, y, vx, vy, color, size, life))
        self.rings.append(ShockwaveRing(x, y, color, max_radius=85, duration=0.25))

    def spawn_dust(self, x, y, count=6):
        for _ in range(count):
            vx = random.uniform(-90, 90)
            vy = random.uniform(-60, -10)
            self.particles.append(Particle(x, y, vx, vy, (180, 180, 195), random.choice([4, 6]), 0.3, gravity=120))

    def spawn_skill_burst(self, x, y, color):
        for _ in range(32):
            vx = random.uniform(-380, 380)
            vy = random.uniform(-350, 120)
            self.particles.append(Particle(x, y, vx, vy, color, random.choice([6, 8, 12]), random.uniform(0.3, 0.65), gravity=200))
        self.rings.append(ShockwaveRing(x, y, color, max_radius=150, duration=0.35))
        self.flash_alpha = 110
        self.flash_color = color

    def spawn_ultimate_cutin(self, portrait, skill_name, color, facing=1, char_id=None):
        headline = None
        if char_id:
            from config import CHARACTER_QUOTES
            q = CHARACTER_QUOTES.get(char_id, {})
            pool = q.get("cutin") or q.get("rage")
            if pool:
                headline = random.choice(pool)
        self.cutins.append(UltimateCutin(portrait, skill_name, color, facing=facing, headline_text=headline))

    def spawn_character_skill(self, char_id, x, y, facing, color, is_ultimate=False, vfx_surf=None):
        style_map = {
            "kaito": "dragon_wave",
            "c1_1": "wind_vortex",
            "c1_3": "tiger_claw",
            "c2_4": "katana_slash",
            "c3_3": "ice_spikes",
            "c3_4": "dark_void",
        }
        style = style_map.get(char_id, "dragon_wave")
        self.skills.append(SkillVisual(style, x, y, facing, color, is_ultimate=is_ultimate, vfx_surf=vfx_surf))
        self.spawn_skill_burst(x, y - 74, color)

    def spawn_speech(self, char_id, x, y, color, category="taunt"):
        from config import CHARACTER_QUOTES
        q_dict = CHARACTER_QUOTES.get(char_id) or CHARACTER_QUOTES.get("kaito", {})
        pool = q_dict.get(category) or ["Kkk, ta tới đây!"]
        text = random.choice(pool)
        # Giới hạn tối đa 2 bong bóng cùng lúc tránh rối mắt
        if len(self.speeches) >= 2:
            self.speeches.pop(0)
        self.speeches.append(SpeechBubble(x, y - 155, text, color, is_rage=(category == "rage")))

    def spawn_floating_text(self, x, y, text, color):
        self.texts.append(FloatingText(x, y, text, color))

    def trigger_shake(self, intensity=8, duration=0.18, hit_stop=0.0):
        self.shake_intensity = max(self.shake_intensity, intensity)
        self.shake_timer = max(self.shake_timer, duration)
        if hit_stop > 0:
            self.hit_stop = max(self.hit_stop, hit_stop)

    def update(self, dt):
        if self.hit_stop > 0:
            self.hit_stop = max(0.0, self.hit_stop - dt)

        for p in self.particles:
            p.update(dt)
        self.particles = [p for p in self.particles if p.life > 0]

        for r in self.rings:
            r.update(dt)
        self.rings = [r for r in self.rings if r.life > 0]

        for sk in self.skills:
            sk.update(dt)
        self.skills = [sk for sk in self.skills if sk.life > 0]

        for ct in self.cutins:
            ct.update(dt)
        self.cutins = [ct for ct in self.cutins if ct.life > 0]

        for sp in self.speeches:
            sp.update(dt)
        self.speeches = [sp for sp in self.speeches if sp.life > 0]

        for t in self.texts:
            t.update(dt)
        self.texts = [t for t in self.texts if t.life > 0]

        if self.shake_timer > 0:
            self.shake_timer = max(0.0, self.shake_timer - dt)
            if self.shake_timer == 0:
                self.shake_intensity = 0

        if self.flash_alpha > 0:
            self.flash_alpha = max(0, self.flash_alpha - int(450 * dt))

    def get_offset(self):
        if self.shake_timer <= 0:
            return 0, 0
        ox = random.randint(-self.shake_intensity, self.shake_intensity)
        oy = random.randint(-self.shake_intensity, self.shake_intensity)
        return ox, oy

    def draw(self, surf, font):
        ox, oy = self.get_offset()
        for r in self.rings:
            r.draw(surf, ox, oy)
        for sk in self.skills:
            sk.draw(surf, ox, oy)
        for ct in self.cutins:
            ct.draw(surf, font, ox, oy)
        for p in self.particles:
            p.draw(surf, ox, oy)
        for t in self.texts:
            t.draw(surf, font, ox, oy)
        for sp in self.speeches:
            sp.draw(surf, font, ox, oy)
        if self.flash_alpha > 0:
            fl = pygame.Surface(surf.get_size(), pygame.SRCALPHA)
            fl.fill((*self.flash_color[:3], self.flash_alpha))
            surf.blit(fl, (0, 0))
