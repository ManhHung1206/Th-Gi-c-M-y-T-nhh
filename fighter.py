import math
import pygame
from config import SCREEN_W, GROUND_Y, GRAVITY


def _lerp_color(c1, c2, t):
    return tuple(max(0, min(255, int(c1[i] + (c2[i] - c1[i]) * t))) for i in range(3))


def _draw_limb(surf, p1, p2, width, color, highlight=None):
    x1, y1 = int(p1[0]), int(p1[1])
    x2, y2 = int(p2[0]), int(p2[1])
    pygame.draw.line(surf, color, (x1, y1), (x2, y2), width)
    pygame.draw.circle(surf, color, (x1, y1), width // 2)
    pygame.draw.circle(surf, color, (x2, y2), width // 2)
    if highlight:
        pygame.draw.line(surf, highlight, (x1, y1 - 1), (x2, y2 - 1), max(2, width // 4))


class Fighter:
    """
    Võ sĩ 2D tự nhiên tỷ lệ chuẩn với dải lụa bay theo vật lý, hiệu ứng tàn ảnh và vệt chém.
    """

    def __init__(self, char_cfg, x, facing=1, is_player=True):
        self.id = char_cfg["id"]
        self.name = char_cfg["name"]
        self.title = char_cfg.get("title", "")
        self.hidden_skill_name = char_cfg.get("hidden_skill", "Bí Kỹ Vô Ảnh")
        self.color = char_cfg["color"]
        self.robe_color = char_cfg.get("robe_color", (34, 48, 76))
        self.scarf_color = char_cfg.get("scarf_color", self.color)
        self.weapon = char_cfg.get("weapon")
        self.is_player = is_player

        self.max_hp = int(char_cfg["hp"])
        self.hp = self.max_hp
        self.atk = int(char_cfg["atk"])
        self.speed = float(char_cfg["speed"])
        self.energy = 0.0

        self.x = float(x)
        self.y = float(GROUND_Y)
        self.vy = 0.0
        self.facing = facing

        self.state = "idle"
        self.state_timer = 0.0
        self.anim_timer = 0.0
        self.hit_applied = False
        self.is_boss = (self.id == "c3_4")
        self.is_dummy = bool(char_cfg.get("is_dummy", False))
        self.anchor_x = float(x)
        self.boss_phase2 = False
        self.rage_triggered = False

        # Đuôi khăn / dải lụa bay theo chuyển động
        self.scarf_pts = [[self.x - facing * i * 10, self.y - 108] for i in range(6)]
        # Tàn ảnh khi tung kỹ năng ẩn / tuyệt chiêu
        self.afterimages = []

    def trigger_attack(self, atk_type, assets, effects=None, sfx_enabled=True):
        if self.state in ("hit", "ko", "victory", "punch", "kick", "special", "hidden"):
            return False
        if atk_type == "special" and self.energy < 100:
            return False
        if atk_type == "hidden" and self.energy < 60:
            return False

        self.state = atk_type
        self.hit_applied = False
        if atk_type == "punch":
            self.state_timer = 0.28
            assets.play_sfx("punch", enabled=sfx_enabled)
        elif atk_type == "kick":
            self.state_timer = 0.38
            assets.play_sfx("kick", enabled=sfx_enabled)
        elif atk_type == "special":
            self.state_timer = 0.50
            self.energy = 0.0
            assets.play_sfx("special", enabled=sfx_enabled)
            if effects:
                effects.spawn_ultimate_cutin(assets.cutins.get(self.id) or assets.portraits.get(self.id), f"{self.name} — {self.hidden_skill_name}", self.color, facing=self.facing, char_id=self.id)
                effects.spawn_character_skill(self.id, self.x, self.y, self.facing, self.color, is_ultimate=True, vfx_surf=assets.vfx.get(self.id))
                effects.trigger_shake(10, 0.35, hit_stop=0.06)
        elif atk_type == "hidden":
            self.state_timer = 0.56
            self.energy = max(0.0, self.energy - 60.0)
            assets.play_sfx("special", enabled=sfx_enabled)
            self.x += self.facing * 52
            if effects:
                effects.spawn_character_skill(self.id, self.x, self.y, self.facing, self.color, is_ultimate=False, vfx_surf=assets.vfx.get(self.id))
                effects.spawn_floating_text(self.x, self.y - 148, self.hidden_skill_name.upper(), self.color)
        return True

    def jump(self, effects=None):
        if self.y >= GROUND_Y - 1 and self.state not in ("hit", "ko", "punch", "kick", "special", "hidden"):
            self.vy = -720.0
            if effects:
                effects.spawn_dust(self.x, GROUND_Y, 7)

    def update(self, dt, move_dir=0, want_block=False, effects=None):
        self.anim_timer += dt

        if self.state_timer > 0:
            self.state_timer -= dt
            if self.state_timer <= 0 and self.state != "ko":
                self.state = "idle"

        if self.state not in ("hit", "ko", "victory", "punch", "kick", "special", "hidden"):
            if want_block and self.y >= GROUND_Y - 1:
                self.state = "block"
            elif move_dir != 0:
                spd = self.speed * (1.20 if self.boss_phase2 else 1.0)
                self.x += move_dir * spd * dt
                self.state = "walk"
            else:
                self.state = "idle"

        was_air = self.y < GROUND_Y - 2
        if self.y < GROUND_Y or self.vy != 0.0:
            self.y += self.vy * dt
            self.vy += GRAVITY * dt
            if self.y >= GROUND_Y:
                self.y = float(GROUND_Y)
                self.vy = 0.0
                if was_air and effects:
                    effects.spawn_dust(self.x, GROUND_Y, 8)

        if self.is_dummy:
            self.x += (self.anchor_x - self.x) * min(1.0, 8.0 * dt)
        self.x = max(72.0, min(SCREEN_W - 72.0, self.x))

        # Cập nhật vật lý khăn bay
        head_x = self.x - self.facing * 6
        head_y = self.y - (112 if not self.is_boss else 128)
        self.scarf_pts[0] = [head_x, head_y]
        for i in range(1, len(self.scarf_pts)):
            px, py = self.scarf_pts[i - 1]
            cx, cy = self.scarf_pts[i]
            wind_x = -self.facing * 12 + math.sin(self.anim_timer * 7 + i) * 3.5
            wind_y = 2.0 + math.cos(self.anim_timer * 6 + i) * 2.5
            tx = px + wind_x
            ty = py + wind_y
            self.scarf_pts[i][0] += (tx - cx) * min(1.0, 18.0 * dt)
            self.scarf_pts[i][1] += (ty - cy) * min(1.0, 18.0 * dt)

        # Lưu tàn ảnh khi tung kỹ năng mạnh
        if self.state in ("hidden", "special") and int(self.anim_timer * 60) % 3 == 0:
            self.afterimages.append({"x": self.x, "y": self.y, "facing": self.facing, "life": 0.22})
        for ag in self.afterimages:
            ag["life"] -= dt
        self.afterimages = [ag for ag in self.afterimages if ag["life"] > 0]

    def check_hit(self, other):
        if self.state not in ("punch", "kick", "special", "hidden"):
            return False
        dur = 0.28 if self.state == "punch" else (0.38 if self.state == "kick" else (0.50 if self.state == "special" else 0.56))
        prog = 1.0 - (self.state_timer / dur)
        if prog < 0.24 or prog > 0.82:
            return False
        reach = 105 if self.state == "punch" else (130 if self.state == "kick" else 168)
        dx = (other.x - self.x) * self.facing
        return (-22 <= dx <= reach) and abs(self.y - other.y) < 92

    def _draw_dummy(self, surf, x, y):
        wobble = math.sin(self.anim_timer * 28.0) * 9.0 if self.state == "hit" else 0.0
        sh_s = pygame.Surface((68, 16), pygame.SRCALPHA)
        pygame.draw.ellipse(sh_s, (0, 0, 0, 130), (0, 0, 68, 16))
        surf.blit(sh_s, (int(x - 34), GROUND_Y - 6))

        wood = (120, 74, 38)
        wood_hi = (168, 112, 62)
        straw = (212, 176, 108)
        # Chân đế gỗ
        pygame.draw.rect(surf, (78, 48, 24), (int(x - 24), int(y - 10), 48, 10), border_radius=3)
        # Trụ đứng
        _draw_limb(surf, (x, y - 8), (x + wobble * 0.5, y - 56), 14, wood, wood_hi)
        # Thân hình nộm rơm
        _draw_limb(surf, (x + wobble * 0.5, y - 52), (x + wobble, y - 96), 30, straw, (236, 206, 140))
        # Hai tay cọc gỗ
        _draw_limb(surf, (x + wobble * 0.9 - 26, y - 84), (x + wobble * 0.9 + 26, y - 84), 10, wood, wood_hi)
        # Vòng tâm ngắm trước ngực
        pygame.draw.circle(surf, (220, 38, 38), (int(x + wobble * 0.8), int(y - 74)), 10, 2)
        pygame.draw.circle(surf, (248, 250, 252), (int(x + wobble * 0.8), int(y - 74)), 4)
        # Đầu hình nộm + băng trán đỏ
        pygame.draw.circle(surf, straw, (int(x + wobble * 1.1), int(y - 114)), 14)
        pygame.draw.line(surf, (220, 38, 38), (int(x + wobble * 1.1 - 13), int(y - 117)), (int(x + wobble * 1.1 + 13), int(y - 117)), 5)

    def _draw_body(self, surf, x, y, f, alpha=255, ghost_mode=False):
        if self.is_dummy and not ghost_mode:
            self._draw_dummy(surf, x, y)
            return
        t = self.anim_timer
        sc = 1.15 if self.is_boss else 1.0
        skin = (234, 188, 154)
        robe = self.robe_color
        robe_hi = _lerp_color(robe, self.color, 0.35)
        belt_col = self.scarf_color
        dark_col = (18, 20, 30)

        if ghost_mode:
            skin = self.color
            robe = self.color
            robe_hi = self.color

        # Bóng tiếp đất mềm mại
        if not ghost_mode:
            h_ratio = max(0.35, 1.0 - (GROUND_Y - y) / 220.0)
            sh_w = int(68 * sc * h_ratio)
            sh_h = int(16 * sc * h_ratio)
            sh_s = pygame.Surface((sh_w, sh_h), pygame.SRCALPHA)
            pygame.draw.ellipse(sh_s, (0, 0, 0, int(135 * h_ratio)), (0, 0, sh_w, sh_h))
            surf.blit(sh_s, (int(x - sh_w // 2), GROUND_Y - sh_h // 2 + 2))

        if self.state == "ko" and not ghost_mode:
            _draw_limb(surf, (x - 42 * f, GROUND_Y - 10), (x + 28 * f, GROUND_Y - 14), int(18 * sc), robe)
            pygame.draw.circle(surf, skin, (int(x + 38 * f), GROUND_Y - 16), int(12 * sc))
            return

        bob = math.sin(t * 5.2) * 3.0 if self.state == "idle" else 0.0
        lean = 0.0
        if self.state == "walk":
            lean = 8 * f
        elif self.state == "hit":
            lean = -16 * f
        elif self.state in ("punch", "hidden", "special"):
            lean = 16 * f
        elif self.state == "kick":
            lean = -10 * f

        hip = (x, y - 54 * sc + bob)
        chest = (x + lean, y - 92 * sc + bob)
        head = (x + lean * 1.15, y - 116 * sc + bob)

        # Dải lụa bay phía sau
        if not ghost_mode and len(self.scarf_pts) >= 2:
            pts = [(int(p[0]), int(p[1])) for p in self.scarf_pts]
            pygame.draw.lines(surf, belt_col, False, pts, 5)

        # Hai chân
        stride = math.sin(t * 12.5) * 24 if self.state == "walk" else 16
        l_knee = (hip[0] - stride * 0.55 * f, y - 28 * sc)
        r_knee = (hip[0] + stride * 0.55 * f, y - 28 * sc)
        l_foot = (hip[0] - stride * f, y - 4)
        r_foot = (hip[0] + stride * f, y - 4)

        if self.state == "kick":
            r_knee = (hip[0] + 42 * f, hip[1] - 10)
            r_foot = (hip[0] + 82 * f, hip[1] - 18)
        elif y < GROUND_Y - 4:
            l_knee = (hip[0] - 12 * f, hip[1] + 20)
            l_foot = (hip[0] - 18 * f, hip[1] + 40)
            r_knee = (hip[0] + 16 * f, hip[1] + 14)
            r_foot = (hip[0] + 10 * f, hip[1] + 34)

        _draw_limb(surf, hip, l_knee, int(13 * sc), dark_col, robe)
        _draw_limb(surf, l_knee, l_foot, int(11 * sc), dark_col)
        _draw_limb(surf, hip, r_knee, int(13 * sc), robe, robe_hi)
        _draw_limb(surf, r_knee, r_foot, int(11 * sc), dark_col)

        # Thân áo võ đạo + đai lưng
        _draw_limb(surf, hip, chest, int(24 * sc), robe, robe_hi)
        pygame.draw.line(surf, belt_col, (int(hip[0] - 13 * sc), int(hip[1])), (int(hip[0] + 13 * sc), int(hip[1])), 5)

        # Đầu, băng trán, tóc / mũ sừng Boss
        pygame.draw.circle(surf, skin, (int(head[0]), int(head[1])), int(13 * sc))
        # Băng trán võ sĩ
        pygame.draw.line(surf, belt_col, (int(head[0] - 12 * sc), int(head[1] - 4 * sc)), (int(head[0] + 12 * sc), int(head[1] - 4 * sc)), 5)
        # Mắt sắc nét
        eye_x = int(head[0] + 6 * f * sc)
        eye_y = int(head[1] - 1 * sc)
        pygame.draw.circle(surf, self.color if self.is_boss else (20, 24, 34), (eye_x, eye_y), 2)

        if self.is_boss and not ghost_mode:
            # Vương miện sừng Chúa Tể
            hx, hy = int(head[0]), int(head[1] - 10 * sc)
            pygame.draw.polygon(surf, (220, 200, 120), [(hx - 6, hy), (hx - 18, hy - 22), (hx - 2, hy - 6)])
            pygame.draw.polygon(surf, (220, 200, 120), [(hx + 6, hy), (hx + 18, hy - 22), (hx + 2, hy - 6)])

        # Tay trước & tay sau
        l_hand = (chest[0] + 22 * f, chest[1] + 10)
        r_hand = (chest[0] + 30 * f, chest[1] + 4)
        if self.state == "punch":
            r_hand = (chest[0] + 74 * f, chest[1] - 2)
        elif self.state == "block":
            l_hand = (chest[0] + 24 * f, chest[1] - 10)
            r_hand = (chest[0] + 28 * f, chest[1] - 4)
        elif self.state in ("special", "hidden"):
            r_hand = (chest[0] + 78 * f, chest[1] - 8)
            l_hand = (chest[0] + 42 * f, chest[1] - 14)

        _draw_limb(surf, (chest[0] - 4 * f, chest[1]), l_hand, int(10 * sc), robe)
        pygame.draw.circle(surf, skin, (int(l_hand[0]), int(l_hand[1])), int(5 * sc))
        _draw_limb(surf, (chest[0] + 4 * f, chest[1]), r_hand, int(10 * sc), robe_hi)
        pygame.draw.circle(surf, skin, (int(r_hand[0]), int(r_hand[1])), int(5 * sc))

        # Vũ khí cho Akira (Katana) và Boss Kurogane (Đại đao)
        if self.weapon and not ghost_mode:
            blade_len = 72 if self.weapon == "greatsword" else 56
            ang = -0.35 if self.state in ("punch", "special", "hidden") else -1.1
            bx = r_hand[0] + math.cos(ang) * blade_len * f
            by = r_hand[1] + math.sin(ang) * blade_len
            pygame.draw.line(surf, (226, 232, 240), (int(r_hand[0]), int(r_hand[1])), (int(bx), int(by)), 4)
            pygame.draw.line(surf, self.color, (int(r_hand[0]), int(r_hand[1])), (int(bx), int(by)), 2)

        # Vệt gió / vệt chém khi ra đòn
        if not ghost_mode and self.state in ("punch", "kick", "special", "hidden"):
            arc_s = pygame.Surface((120, 90), pygame.SRCALPHA)
            rect = pygame.Rect(10, 10, 100, 70)
            st_a = -0.7 if f == 1 else 2.4
            en_a = 0.8 if f == 1 else 3.9
            pygame.draw.arc(arc_s, (*self.color, 185), rect, st_a, en_a, 5)
            ax = int(x + (25 * f) - 60)
            ay = int(chest[1] - 35)
            surf.blit(arc_s, (ax, ay))

        # Khiên năng lượng mờ khi đỡ đòn
        if not ghost_mode and self.state == "block":
            sh = pygame.Surface((46, 96), pygame.SRCALPHA)
            pygame.draw.ellipse(sh, (*self.color, 75), (0, 0, 46, 96))
            pygame.draw.ellipse(sh, (*self.color, 200), (0, 0, 46, 96), 2)
            surf.blit(sh, (int(x + 16 * f - 23), int(chest[1] - 26)))

    def _get_sprite_frame(self, frames, extra_frames=None):
        # Sử dụng sprite chuyên biệt cho Nhảy, Đỡ, Bị đánh, và Tung Skill nếu có
        if extra_frames and len(extra_frames) >= 4:
            if self.y < GROUND_Y - 6 and self.state in ("idle", "walk"):
                # Nhảy: lên -> đỉnh -> rơi -> đáp
                if self.vy < -220:
                    idx = 1
                elif self.vy < 140:
                    idx = 2
                else:
                    idx = 3
                return extra_frames[0][idx]
            if self.state == "block":
                idx = int(self.anim_timer * 8) % len(extra_frames[1])
                return extra_frames[1][idx]
            if self.state == "victory":
                # Mỗi nhân vật có tư thế chiến thắng riêng
                if self.id in ("kaito", "ryu"):
                    return extra_frames[0][1]  # Giơ nắm đấm ăn mừng
                elif self.id in ("c1_1", "ai_kenji", "c1_2"):
                    return extra_frames[3][3]  # Thế võ Làng Trúc
                elif self.id in ("c1_3", "ai_ryuji", "c1_4"):
                    return extra_frames[3][0]  # Gồng khí Mãnh Hổ
                elif self.id in ("c2_4", "ai_akira", "c2_1", "c2_2", "c2_3"):
                    return extra_frames[1][0]  # Thu kiếm Katana
                elif self.id in ("c3_3", "c3_1", "c3_2"):
                    return extra_frames[1][2]  # Khoanh tay Hộ Pháp Tuyết Sơn
                else:
                    return extra_frames[1][1]  # Dựng Đại Đao uy nghiêm
            if self.state in ("hit", "ko"):
                prog = max(0.0, min(0.99, 1.0 - (self.state_timer / 0.35))) if self.state == "hit" else 0.6
                idx = min(len(extra_frames[2]) - 1, int(prog * len(extra_frames[2])))
                return extra_frames[2][idx]
            if self.state in ("hidden", "special"):
                dur = 0.50 if self.state == "special" else 0.56
                prog = max(0.0, min(0.99, 1.0 - (self.state_timer / dur)))
                idx = min(len(extra_frames[3]) - 1, int(prog * len(extra_frames[3])))
                return extra_frames[3][idx]

        row_map = {
            "idle": 0, "walk": 0,
            "punch": 1, "special": 1, "hidden": 1,
            "kick": 2,
            "block": 3, "hit": 3, "ko": 3,
        }
        r = row_map.get(self.state, 0)
        if r >= len(frames):
            r = 0
        row = frames[r]
        if self.state == "walk":
            idx = int(self.anim_timer * 10) % len(row)
        elif self.state in ("punch", "kick", "special", "hidden"):
            dur = 0.28 if self.state == "punch" else (0.38 if self.state == "kick" else 0.52)
            prog = max(0.0, min(0.99, 1.0 - (self.state_timer / dur)))
            idx = int(prog * len(row))
        else:
            idx = int(self.anim_timer * 5) % len(row)
        return row[idx]

    def draw(self, surf, ox=0, oy=0, assets=None):
        frames = assets.sprites.get(self.id) if (assets and not self.is_dummy) else None
        if frames:
            sc = 1.12 if self.is_boss else 1.0
            x, y = self.x + ox, self.y + oy
            # Bóng tiếp đất
            h_ratio = max(0.35, 1.0 - (GROUND_Y - y) / 220.0)
            sh_w, sh_h = int(74 * sc * h_ratio), int(16 * sc * h_ratio)
            sh_s = pygame.Surface((sh_w, sh_h), pygame.SRCALPHA)
            pygame.draw.ellipse(sh_s, (0, 0, 0, int(135 * h_ratio)), (0, 0, sh_w, sh_h))
            surf.blit(sh_s, (int(x - sh_w // 2), int(GROUND_Y + oy - sh_h // 2 + 2)))

            extra_frames = assets.extra_sprites.get(self.id) if hasattr(assets, 'extra_sprites') else None
            frame = self._get_sprite_frame(frames, extra_frames)
            if sc != 1.0:
                fw, fh = frame.get_size()
                frame = pygame.transform.smoothscale(frame, (int(fw * sc), int(fh * sc)))

            # Vẽ tàn ảnh
            for ag in self.afterimages:
                ag_f = pygame.transform.flip(frame, True, False) if ag["facing"] == -1 else frame.copy()
                ag_f.set_alpha(int(110 * (ag["life"] / 0.22)))
                aw, ah = ag_f.get_size()
                surf.blit(ag_f, (int(ag["x"] + ox - aw // 2), int(ag["y"] + oy - ah + 6)))

            # Hào quang Boss / Đầy Nộ
            if (self.boss_phase2 or self.energy >= 100) and self.state != "ko":
                pulse = int(46 + math.sin(self.anim_timer * 8) * 6)
                aura = pygame.Surface((pulse * 2, pulse * 2), pygame.SRCALPHA)
                pygame.draw.circle(aura, (*self.color, 45), (pulse, pulse), pulse)
                surf.blit(aura, (int(x - pulse), int(y - 82 - pulse)))

            draw_img = pygame.transform.flip(frame, True, False) if self.facing == -1 else frame
            if self.state == "ko":
                draw_img = pygame.transform.rotate(draw_img, 88 * self.facing)
                dw, dh = draw_img.get_size()
                surf.blit(draw_img, (int(x - dw // 2), int(GROUND_Y + oy - dh // 2 - 12)))
                return

            if self.state == "victory":
                # Hào quang chiến thắng riêng theo màu nhân vật
                pulse = int(52 + math.sin(self.anim_timer * 7) * 8)
                v_aura = pygame.Surface((pulse * 2, pulse * 2), pygame.SRCALPHA)
                pygame.draw.circle(v_aura, (*self.color, 55), (pulse, pulse), pulse)
                pygame.draw.circle(v_aura, (*self.color, 170), (pulse, pulse), pulse, 3)
                surf.blit(v_aura, (int(x - pulse), int(y - 86 - pulse)))

            if self.state == "hit":
                draw_img = draw_img.copy()
                draw_img.fill((255, 130, 130, 255), special_flags=pygame.BLEND_RGBA_MULT)

            dw, dh = draw_img.get_size()
            bob = int(math.sin(self.anim_timer * 5.2) * 2.0) if self.state == "idle" else 0
            surf.blit(draw_img, (int(x - dw // 2), int(y - dh + 6 + bob)))

            if self.state in ("punch", "kick", "special", "hidden"):
                arc_s = pygame.Surface((120, 90), pygame.SRCALPHA)
                st_a = -0.7 if self.facing == 1 else 2.4
                en_a = 0.8 if self.facing == 1 else 3.9
                pygame.draw.arc(arc_s, (*self.color, 185), pygame.Rect(10, 10, 100, 70), st_a, en_a, 5)
                surf.blit(arc_s, (int(x + (25 * self.facing) - 60), int(y - 125)))
            elif self.state == "block":
                sh = pygame.Surface((46, 110), pygame.SRCALPHA)
                pygame.draw.ellipse(sh, (*self.color, 65), (0, 0, 46, 110))
                pygame.draw.ellipse(sh, (*self.color, 190), (0, 0, 46, 110), 2)
                surf.blit(sh, (int(x + 20 * self.facing - 23), int(y - 135)))
            return

        # Fallback cho hình nộm hoặc khi chưa có sprite
        for ag in self.afterimages:
            ghost = pygame.Surface((220, 180), pygame.SRCALPHA)
            self._draw_body(ghost, 110, 165, ag["facing"], ghost_mode=True)
            ghost.set_alpha(int(120 * (ag["life"] / 0.22)))
            surf.blit(ghost, (int(ag["x"] - 110 + ox), int(ag["y"] - 165 + oy)))

        if (self.boss_phase2 or self.energy >= 100) and self.state != "ko":
            pulse = int(42 + math.sin(self.anim_timer * 8) * 6)
            aura = pygame.Surface((pulse * 2, pulse * 2), pygame.SRCALPHA)
            pygame.draw.circle(aura, (*self.color, 45), (pulse, pulse), pulse)
            surf.blit(aura, (int(self.x - pulse + ox), int(self.y - 72 - pulse + oy)))

        self._draw_body(surf, self.x + ox, self.y + oy, self.facing)
