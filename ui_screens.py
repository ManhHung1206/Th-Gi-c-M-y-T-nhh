import math
import pygame
from config import (
    SCREEN_W, SCREEN_H, C_BG, C_PANEL, C_BORDER, C_WHITE, C_GOLD,
    C_YELLOW, C_CYAN, C_RED, C_GREEN, C_GRAY
)


class Button:
    def __init__(self, rect, text, action, color=C_GOLD, locked=False):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.action = action
        self.color = color
        self.locked = locked
        self.hovered = False

    def handle_event(self, event, mouse_pos):
        if self.locked:
            self.hovered = False
            return None
        self.hovered = self.rect.collidepoint(mouse_pos)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.hovered:
            return self.action
        return None

    def draw(self, surf, assets):
        if self.locked:
            bg = (14, 16, 26)
            border = (48, 54, 70)
            txt_col = C_GRAY
        else:
            bg = (180, 83, 9) if self.hovered else (18, 24, 42)
            border = self.color if self.hovered else C_BORDER
            txt_col = C_WHITE

        pygame.draw.rect(surf, bg, self.rect, border_radius=8)
        pygame.draw.rect(surf, border, self.rect, 2, border_radius=8)
        txt = assets.fonts["h2"].render(self.text, True, txt_col)
        surf.blit(txt, (self.rect.centerx - txt.get_width() // 2, self.rect.centery - txt.get_height() // 2))


def draw_panel(surf, rect, border_color=C_BORDER):
    s = pygame.Surface((rect[2], rect[3]), pygame.SRCALPHA)
    s.fill((14, 18, 32, 224))
    surf.blit(s, (rect[0], rect[1]))
    pygame.draw.rect(surf, border_color, rect, 2, border_radius=8)


def draw_wrapped_text(surf, text, font, color, rect, line_height=22):
    words = text.split(" ")
    lines = []
    cur = ""
    for w in words:
        test = (cur + " " + w).strip()
        if font.size(test)[0] <= rect[2] - 20:
            cur = test
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    y = rect[1] + 8
    for ln in lines:
        img = font.render(ln, True, color)
        surf.blit(img, (rect[0] + 10, y))
        y += line_height


# 1. MENU CHÍNH
def draw_main_menu(surf, assets, arena, buttons, pose_status, save_info):
    arena.set_theme("sakura_sunset", "bg_c1_2.png")
    arena.draw(surf)
    overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
    overlay.fill((8, 10, 20, 145))
    surf.blit(overlay, (0, 0))

    draw_panel(surf, (SCREEN_W // 2 - 220, 26, 440, 68), C_GOLD)
    title = assets.fonts["title"].render("VUA ĐẤU TRƯỜNG", True, C_GOLD)
    surf.blit(title, (SCREEN_W // 2 - title.get_width() // 2, 39))

    for b in buttons:
        b.draw(surf, assets)

    prog_txt = f"Tiến trình: {save_info} | {pose_status} | Nhấn Q để thoát"
    foot = assets.fonts["small"].render(prog_txt, True, C_YELLOW)
    surf.blit(foot, (SCREEN_W // 2 - foot.get_width() // 2, SCREEN_H - 26))


# 2. CHỌN MÀN THI ĐẤU (Mở khóa theo tiến trình)
def draw_stage_select(surf, assets, arena, stages, max_unlocked, stage_buttons, back_btn, notice_text=""):
    arena.set_theme("bamboo_dawn", "bg_c1_1.png")
    arena.draw(surf)
    overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
    overlay.fill((8, 10, 20, 180))
    surf.blit(overlay, (0, 0))

    title = assets.fonts["title"].render("CHỌN MÀN THI ĐẤU", True, C_GOLD)
    surf.blit(title, (SCREEN_W // 2 - title.get_width() // 2, 22))
    sub_txt = "Đã mở khóa toàn bộ 5 màn! Chọn bất kỳ màn nào để đấu lại." if max_unlocked >= len(stages) - 1 else "Hoàn thành màn trước để mở khóa màn tiếp theo"
    sub = assets.fonts["body"].render(sub_txt, True, C_CYAN)
    surf.blit(sub, (SCREEN_W // 2 - sub.get_width() // 2, 66))

    for i, st in enumerate(stages):
        btn = stage_buttons[i]
        unlocked = (i <= max_unlocked)
        r = btn.rect
        border_col = (C_GOLD if btn.hovered else st["color"]) if unlocked else (52, 58, 74)
        draw_panel(surf, (r.x, r.y, r.w, r.h), border_col)

        port = assets.portraits.get(st["id"])
        if port:
            p_scaled = pygame.transform.smoothscale(port, (56, 56))
            if not unlocked:
                p_scaled.set_alpha(80)
            surf.blit(p_scaled, (r.x + 12, r.y + 8))

        st_title = f"Màn {st['stage_num']}: {st['arena']}  -  Đối thủ: {st['name']} ({st['diff']})"
        t_col = C_WHITE if unlocked else C_GRAY
        surf.blit(assets.fonts["h2"].render(st_title, True, t_col), (r.x + 82, r.y + 10))

        info_str = f"Danh hiệu: {st['title']} | Skill ẩn: {st['hidden_skill']}" if unlocked else "Chưa mở khóa - Hãy chiến thắng màn trước để mở"
        surf.blit(assets.fonts["small"].render(info_str, True, C_YELLOW if unlocked else C_GRAY), (r.x + 82, r.y + 38))

        badge_txt = "VÀO ĐẤU" if unlocked else "ĐANG KHÓA"
        badge_col = C_GREEN if unlocked else C_RED
        b_img = assets.fonts["h2"].render(badge_txt, True, badge_col)
        surf.blit(b_img, (r.right - b_img.get_width() - 18, r.centery - b_img.get_height() // 2))

    if notice_text:
        n_img = assets.fonts["body"].render(notice_text, True, C_RED)
        surf.blit(n_img, (SCREEN_W // 2 - n_img.get_width() // 2, 446))

    back_btn.draw(surf, assets)


# 3. ĐOẠN PHIM DẪN DẮT CỐT TRUYỆN (MOTION-COMIC KEN BURNS + HIỆU ỨNG THỜI TIẾT)
def draw_cutscene(surf, assets, arena, scene_cfg, typed_text, scene_idx, total_scenes, scene_time=0.0, title_prefix="Cốt truyện"):
    bg_name = scene_cfg.get("bg", "bg_c1_1.png")
    story_img = assets.story_images.get(bg_name) if hasattr(assets, "story_images") else None
    if story_img is not None:
        iw, ih = story_img.get_size()
        # Ken Burns hiệu ứng zoom nhẹ & lia máy mượt mà như phim
        zoom = 1.0 + min(0.08, scene_time * 0.012)
        zw, zh = int(iw * zoom), int(ih * zoom)
        scaled = pygame.transform.smoothscale(story_img, (zw, zh))
        pan_x = -int((zw - SCREEN_W) * min(1.0, scene_time * 0.08))
        pan_y = -(zh - SCREEN_H) // 2
        surf.blit(scaled, (max(-(zw - SCREEN_W), min(0, pan_x)), max(-(zh - SCREEN_H), min(0, pan_y))))
    else:
        arena.set_background(bg_name)
        arena.draw(surf)

    # Hạt không khí điện ảnh (lá trúc, hoa anh đào, mưa, tuyết, tàn lửa)
    fx_mode = scene_cfg.get("fx", "leaves")
    t = scene_time
    if fx_mode == "rain":
        for i in range(28):
            rx = int((i * 73 + t * 240) % SCREEN_W)
            ry = int((i * 59 + t * 520) % (SCREEN_H - 165))
            pygame.draw.line(surf, (186, 230, 253), (rx, ry), (rx - 6, ry + 16), 1)
    elif fx_mode == "snow":
        for i in range(26):
            sx = int((i * 97 + math.sin(t * 1.6 + i) * 28 + t * 22) % SCREEN_W)
            sy = int((i * 61 + t * 65) % (SCREEN_H - 165))
            pygame.draw.circle(surf, (224, 242, 254), (sx, sy), 2 + (i % 2))
    elif fx_mode == "sakura":
        for i in range(18):
            px = int((i * 107 + t * 55 + math.sin(t * 2 + i) * 20) % SCREEN_W)
            py = int((i * 71 + t * 48) % (SCREEN_H - 165))
            pygame.draw.ellipse(surf, (251, 182, 206), (px, py, 7, 4))
    elif fx_mode == "embers":
        for i in range(22):
            ex = int((i * 89 + math.sin(t * 2.5 + i) * 18) % SCREEN_W)
            ey = int((SCREEN_H - 170) - ((i * 53 + t * 75) % (SCREEN_H - 180)))
            pygame.draw.circle(surf, (251, 146, 60) if i % 2 == 0 else (192, 132, 252), (ex, ey), 2)
    else:
        for i in range(14):
            lx = int((i * 127 + t * 45) % SCREEN_W)
            ly = int((i * 83 + t * 38 + math.sin(t * 2 + i) * 12) % (SCREEN_H - 165))
            pygame.draw.ellipse(surf, (167, 243, 208), (lx, ly, 8, 3))

    # Thanh đen điện ảnh trên & khung hội thoại dưới
    pygame.draw.rect(surf, (4, 6, 14), (0, 0, SCREEN_W, 46))
    pygame.draw.rect(surf, (4, 6, 14), (0, SCREEN_H - 160, SCREEN_W, 160))

    port = assets.portraits.get(scene_cfg["portrait"])
    if port:
        draw_panel(surf, (36, SCREEN_H - 146, 128, 128), scene_cfg["color"])
        p_scaled = pygame.transform.smoothscale(port, (120, 120))
        surf.blit(p_scaled, (40, SCREEN_H - 142))

    draw_panel(surf, (182, SCREEN_H - 146, 742, 128), scene_cfg["color"])
    spk = assets.fonts["h2"].render(scene_cfg["speaker"], True, scene_cfg["color"])
    surf.blit(spk, (198, SCREEN_H - 136))
    draw_wrapped_text(surf, typed_text, assets.fonts["body"], C_WHITE, (198, SCREEN_H - 108, 710, 64), 22)





# 4. MÀN HÌNH ĐỐI ĐẦU (VERSUS)
def draw_versus_screen(surf, assets, arena, p1_cfg, stage_cfg, countdown):
    arena.set_theme(stage_cfg["theme"], stage_cfg.get("bg"))
    arena.draw(surf)
    overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
    overlay.fill((10, 12, 24, 165))
    surf.blit(overlay, (0, 0))

    hdr = f"Màn {stage_cfg['stage_num']}/5: {stage_cfg['arena']} ({stage_cfg['diff']})"
    title = assets.fonts["h1"].render(hdr, True, C_GOLD)
    surf.blit(title, (SCREEN_W // 2 - title.get_width() // 2, 26))

    draw_panel(surf, (95, 95, 220, 235), C_CYAN)
    p1_port = assets.portraits.get(p1_cfg["id"])
    if p1_port:
        surf.blit(pygame.transform.smoothscale(p1_port, (150, 150)), (130, 110))
    n1 = assets.fonts["h2"].render(p1_cfg["name"], True, C_CYAN)
    surf.blit(n1, (205 - n1.get_width() // 2, 272))
    sk1 = assets.fonts["small"].render(f"Skill ẩn: {p1_cfg['hidden_skill']}", True, C_YELLOW)
    surf.blit(sk1, (205 - sk1.get_width() // 2, 298))

    vs = assets.fonts["title"].render("VS", True, C_RED)
    surf.blit(vs, (SCREEN_W // 2 - vs.get_width() // 2, 190))

    draw_panel(surf, (645, 95, 220, 235), stage_cfg["color"])
    p2_port = assets.portraits.get(stage_cfg["id"])
    if p2_port:
        surf.blit(pygame.transform.smoothscale(p2_port, (150, 150)), (680, 110))
    n2 = assets.fonts["h2"].render(stage_cfg["name"], True, stage_cfg["color"])
    surf.blit(n2, (755 - n2.get_width() // 2, 272))
    sk2 = assets.fonts["small"].render(stage_cfg["title"], True, C_YELLOW)
    surf.blit(sk2, (755 - sk2.get_width() // 2, 298))

    draw_panel(surf, (95, 355, 770, 105), C_GOLD)
    st_lbl = assets.fonts["h2"].render(f"Đối thủ: {stage_cfg['name']} - {stage_cfg['title']}", True, C_GOLD)
    surf.blit(st_lbl, (115, 368))
    info = f"Máu: {stage_cfg['hp']} | Công: {stage_cfg['atk']} | Kỹ năng ẩn: {stage_cfg['hidden_skill']}"
    surf.blit(assets.fonts["body"].render(info, True, C_WHITE), (115, 405))

    cd = assets.fonts["h2"].render(f"Vào trận sau {max(1, int(countdown) + 1)} giây... (Nhấn SPACE để vào ngay)", True, C_YELLOW)
    surf.blit(cd, (SCREEN_W // 2 - cd.get_width() // 2, 485))


# 5. GIAO DIỆN CHIẾN ĐẤU + ĐẤU TẬP + CAM GÓC NHỎ
def draw_gameplay_hud(surf, assets, p1, p2, timer, round_num, p1_wins, p2_wins, combo, pose_ctrl, banner_text, stage_num, is_training=False):
    p1_ratio = max(0.0, p1.hp / p1.max_hp)
    pygame.draw.rect(surf, (20, 24, 38), (30, 24, 380, 26), border_radius=4)
    pygame.draw.rect(surf, C_CYAN, (30 + int(380 * (1 - p1_ratio)), 24, int(380 * p1_ratio), 26), border_radius=4)
    pygame.draw.rect(surf, C_WHITE, (30, 24, 380, 26), 2, border_radius=4)

    e_ratio = max(0.0, min(1.0, p1.energy / 100.0))
    pygame.draw.rect(surf, (20, 24, 38), (30, 56, 300, 12), border_radius=3)
    e_col = C_YELLOW if e_ratio >= 1.0 else (C_CYAN if e_ratio >= 0.6 else C_GOLD)
    pygame.draw.rect(surf, e_col, (30, 56, int(300 * e_ratio), 12), border_radius=3)
    pygame.draw.line(surf, C_WHITE, (30 + 180, 56), (30 + 180, 68), 2)
    pygame.draw.rect(surf, C_BORDER, (30, 56, 300, 12), 1, border_radius=3)

    p2_ratio = max(0.0, p2.hp / p2.max_hp)
    pygame.draw.rect(surf, (20, 24, 38), (550, 24, 380, 26), border_radius=4)
    pygame.draw.rect(surf, C_RED, (550, 24, int(380 * p2_ratio), 26), border_radius=4)
    pygame.draw.rect(surf, C_WHITE, (550, 24, 380, 26), 2, border_radius=4)

    if not is_training:
        e2_ratio = max(0.0, min(1.0, p2.energy / 100.0))
        pygame.draw.rect(surf, (20, 24, 38), (630, 56, 300, 12), border_radius=3)
        pygame.draw.rect(surf, C_GOLD, (630 + int(300 * (1 - e2_ratio)), 56, int(300 * e2_ratio), 12), border_radius=3)
        pygame.draw.rect(surf, C_BORDER, (630, 56, 300, 12), 1, border_radius=3)

    n1 = assets.fonts["h2"].render(p1.name, True, C_WHITE)
    n2_txt = p2.name + (" (Cuồng nộ)" if p2.boss_phase2 else "")
    n2 = assets.fonts["h2"].render(n2_txt, True, C_WHITE)
    surf.blit(n1, (32, 74))
    surf.blit(n2, (928 - n2.get_width(), 74))

    if is_training:
        t_img = assets.fonts["h1"].render("ĐẤU TẬP", True, C_GREEN)
        r_img = assets.fonts["small"].render("Nộ tự hồi nhanh để tập Skill", True, C_YELLOW)
        surf.blit(t_img, (SCREEN_W // 2 - t_img.get_width() // 2, 16))
        surf.blit(r_img, (SCREEN_W // 2 - r_img.get_width() // 2, 48))
    else:
        for i in range(2):
            pygame.draw.circle(surf, C_CYAN if i < p1_wins else C_BORDER, (395 - i * 20, 84), 6)
            pygame.draw.circle(surf, C_RED if i < p2_wins else C_BORDER, (565 + i * 20, 84), 6)

        t_img = assets.fonts["title"].render(f"{int(timer):02d}", True, C_GOLD)
        r_img = assets.fonts["small"].render(f"Màn {stage_num}/5 | Hiệp {round_num}", True, C_WHITE)
        surf.blit(t_img, (SCREEN_W // 2 - t_img.get_width() // 2, 12))
        surf.blit(r_img, (SCREEN_W // 2 - r_img.get_width() // 2, 54))

    if combo >= 2:
        c_img = assets.fonts["h1"].render(f"{combo} Liên hoàn!", True, C_YELLOW)
        surf.blit(c_img, (32, 110))

    cam_x, cam_y = SCREEN_W - 192, 106
    draw_panel(surf, (cam_x - 4, cam_y - 4, 184, 162), C_CYAN if pose_ctrl.enabled else C_BORDER)
    if pose_ctrl.enabled and pose_ctrl.last_preview is not None:
        cam_img = pose_ctrl.last_preview
        if cam_img.get_size() != (176, 132):
            cam_img = pygame.transform.smoothscale(cam_img, (176, 132))
        surf.blit(cam_img, (cam_x, cam_y))
        act_img = assets.fonts["small"].render(f"Tay: {pose_ctrl.current_action}", True, C_YELLOW)
        surf.blit(act_img, (cam_x + 4, cam_y + 136))
    else:
        surf.blit(assets.fonts["small"].render("Camera AI: Tắt", True, C_GRAY), (cam_x + 36, cam_y + 52))
        surf.blit(assets.fonts["small"].render("(Đang dùng phím phụ)", True, C_GRAY), (cam_x + 18, cam_y + 74))

    if banner_text:
        draw_panel(surf, (SCREEN_W // 2 - 220, SCREEN_H // 2 - 55, 440, 110), C_GOLD)
        b_img = assets.fonts["h1"].render(banner_text, True, C_YELLOW)
        surf.blit(b_img, (SCREEN_W // 2 - b_img.get_width() // 2, SCREEN_H // 2 - b_img.get_height() // 2))

    if is_training:
        hint_str = "Tập tự do: A/D Di chuyển | W Nhảy | S Đỡ | J Đấm | K Đá | H Skill ẩn | L Tuyệt chiêu | R Hồi hình nộm | ESC Tạm dừng"
    else:
        hint_str = "Phím phụ: A/D Di chuyển | W Nhảy | S Đỡ | J Đấm | K Đá | H Skill ẩn | L Tuyệt chiêu | ESC Tạm dừng | Q Thoát"
    hint = assets.fonts["small"].render(hint_str, True, C_GRAY)
    surf.blit(hint, (SCREEN_W // 2 - hint.get_width() // 2, SCREEN_H - 22))


# 6. TẠM DỪNG
def draw_pause_menu(surf, assets, buttons):
    overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 185))
    surf.blit(overlay, (0, 0))
    draw_panel(surf, (SCREEN_W // 2 - 190, 95, 380, 350), C_GOLD)
    title = assets.fonts["title"].render("TẠM DỪNG", True, C_GOLD)
    surf.blit(title, (SCREEN_W // 2 - title.get_width() // 2, 115))
    for b in buttons:
        b.draw(surf, assets)


# 7. HƯỚNG DẪN CHƠI
def draw_tutorial(surf, assets, buttons):
    surf.fill(C_BG)
    title = assets.fonts["title"].render("HƯỚNG DẪN ĐIỀU KHIỂN", True, C_GOLD)
    surf.blit(title, (SCREEN_W // 2 - title.get_width() // 2, 26))

    draw_panel(surf, (50, 95, 420, 330), C_GOLD)
    surf.blit(assets.fonts["h2"].render("CAMERA AI: CỬ CHỈ 2 BÀN TAY", True, C_GOLD), (68, 112))
    mp_lines = [
        "TAY TRÁI (nửa trái khung hình):",
        "  - Chỉ 1 ngón trỏ trái/phải : Lùi / Tiến",
        "  - Xòe cả 5 ngón tay        : Nhảy",
        "  - Nắm chặt bàn tay (0 ngón): Đỡ đòn",
        "",
        "TAY PHẢI (nửa phải khung hình):",
        "  - Giơ 1 ngón : Đấm",
        "  - Giơ 2 ngón : Đá",
        "  - Giơ 3 ngón : Kỹ năng ẩn (60% Nộ)",
        "  - Giơ 5 ngón : Tuyệt chiêu (100% Nộ)",
    ]
    for i, ln in enumerate(mp_lines):
        surf.blit(assets.fonts["body"].render(ln, True, C_WHITE), (68, 148 + i * 26))

    draw_panel(surf, (490, 95, 420, 330), C_CYAN)
    surf.blit(assets.fonts["h2"].render("BÀN PHÍM (PHÍM PHỤ)", True, C_CYAN), (510, 112))
    kb_lines = [
        "Di chuyển và phòng thủ:",
        "  - Phím A / D : Lùi / Tiến",
        "  - Phím W / S : Nhảy / Đỡ đòn",
        "",
        "Tấn công:",
        "  - Phím J : Đấm",
        "  - Phím K : Đá",
        "  - Phím H : Kỹ năng ẩn (60% Nộ)",
        "  - Phím L : Tuyệt chiêu (100% Nộ)",
        "  - Phím Q : Thoát chương trình",
    ]
    for i, ln in enumerate(kb_lines):
        surf.blit(assets.fonts["body"].render(ln, True, C_WHITE), (510, 148 + i * 26))

    for b in buttons:
        b.draw(surf, assets)


# 8 & 9. CHIẾN THẮNG / THẤT BẠI
def draw_outcome_screen(surf, assets, won, is_final_boss, buttons):
    overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
    overlay.fill((8, 10, 20, 215))
    surf.blit(overlay, (0, 0))

    draw_panel(surf, (SCREEN_W // 2 - 260, 120, 520, 290), C_GOLD if won else C_RED)
    if won:
        t_str = "HOÀN THÀNH CỐT TRUYỆN!" if is_final_boss else "CHIẾN THẮNG!"
        col = C_GOLD
        sub = "Bạn đã đánh bại Chúa Tể Kurogane và trở thành Tân Vua Đấu Trường!" if is_final_boss else "Bạn đã vượt qua thử thách và mở khóa màn tiếp theo."
    else:
        t_str = "THẤT BẠI!"
        col = C_RED
        sub = "Đừng nản chí. Hãy thử lại và nắm bắt nhịp ra đòn của đối thủ."

    title = assets.fonts["title"].render(t_str, True, col)
    surf.blit(title, (SCREEN_W // 2 - title.get_width() // 2, 155))
    draw_wrapped_text(surf, sub, assets.fonts["body"], C_WHITE, (SCREEN_W // 2 - 230, 220, 460, 80))

    for b in buttons:
        b.draw(surf, assets)


# 10. KẾT QUẢ TRẬN ĐẤU
def draw_results_screen(surf, assets, stats, won, buttons):
    surf.fill(C_BG)
    title = assets.fonts["title"].render("KẾT QUẢ TRẬN ĐẤU", True, C_GOLD if won else C_RED)
    surf.blit(title, (SCREEN_W // 2 - title.get_width() // 2, 42))

    draw_panel(surf, (220, 120, 520, 250), C_GOLD)
    rows = [
        ("Kết quả:", "CHIẾN THẮNG" if won else "THẤT BẠI"),
        ("Thời gian trận đấu:", f"{int(stats['time'])} giây"),
        ("Chuỗi liên hoàn tối đa:", f"{stats['max_combo']} đòn"),
        ("Tổng sát thương gây ra:", f"{stats['dmg_dealt']} máu"),
        ("Xếp hạng:", stats["rank"]),
    ]
    for i, (k, v) in enumerate(rows):
        y = 148 + i * 42
        surf.blit(assets.fonts["h2"].render(k, True, C_GRAY), (250, y))
        val_col = C_YELLOW if k == "Xếp hạng:" else C_WHITE
        v_img = assets.fonts["h2"].render(v, True, val_col)
        surf.blit(v_img, (710 - v_img.get_width(), y))

    for b in buttons:
        b.draw(surf, assets)


# 11. CÀI ĐẶT
def draw_settings_screen(surf, assets, buttons, settings_state, pose_status):
    surf.fill(C_BG)
    title = assets.fonts["title"].render("CÀI ĐẶT HỆ THỐNG", True, C_GOLD)
    surf.blit(title, (SCREEN_W // 2 - title.get_width() // 2, 34))

    draw_panel(surf, (140, 100, 680, 210), C_CYAN)

    bgm_pct = int(round(settings_state["bgm_vol"] * 100)) if settings_state["bgm"] else 0
    sfx_pct = int(round(settings_state["sfx_vol"] * 100)) if settings_state["sfx"] else 0

    # Thanh âm lượng Nhạc nền
    bgm_lbl = f"Nhạc nền: {'Đang bật' if settings_state['bgm'] and bgm_pct > 0 else 'Đang tắt'} ({bgm_pct}%)"
    surf.blit(assets.fonts["h2"].render(bgm_lbl, True, C_WHITE), (168, 122))
    pygame.draw.rect(surf, (28, 34, 54), (168, 152, 410, 16), border_radius=6)
    if bgm_pct > 0:
        pygame.draw.rect(surf, C_CYAN, (168, 152, int(410 * (bgm_pct / 100.0)), 16), border_radius=6)
    pygame.draw.rect(surf, C_BORDER, (168, 152, 410, 16), 2, border_radius=6)

    # Thanh âm lượng Âm thanh hiệu ứng
    sfx_lbl = f"Âm thanh hiệu ứng: {'Đang bật' if settings_state['sfx'] and sfx_pct > 0 else 'Đang tắt'} ({sfx_pct}%)"
    surf.blit(assets.fonts["h2"].render(sfx_lbl, True, C_WHITE), (168, 188))
    pygame.draw.rect(surf, (28, 34, 54), (168, 218, 410, 16), border_radius=6)
    if sfx_pct > 0:
        pygame.draw.rect(surf, C_GOLD, (168, 218, int(410 * (sfx_pct / 100.0)), 16), border_radius=6)
    pygame.draw.rect(surf, C_BORDER, (168, 218, 410, 16), 2, border_radius=6)

    cam_clean = pose_status.replace("Camera AI: ", "")
    surf.blit(assets.fonts["body"].render(f"Camera AI: {cam_clean}", True, C_YELLOW), (168, 260))

    for b in buttons:
        b.draw(surf, assets)
