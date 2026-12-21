import os
import wave
import random
import numpy as np
from PIL import Image, ImageDraw

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")

for sub in ("sprites", "portraits", "backgrounds", "ui", "audio"):
    os.makedirs(os.path.join(ASSETS_DIR, sub), exist_ok=True)

STATES = ["idle", "walk", "punch", "kick", "block", "hit", "special", "ko"]

CHARACTERS_PALETTE = {
    "kaito": {"skin": (240, 195, 155, 255), "hair": (25, 30, 45, 255), "gi": (30, 64, 175, 255), "gi_dark": (20, 42, 120, 255), "belt": (245, 158, 11, 255), "accent": (34, 211, 238, 255), "headband": (239, 68, 68, 255), "weapon": None},
    # Chuong 1: Co dien
    "c1_1": {"skin": (230, 185, 145, 255), "hair": (50, 40, 35, 255), "gi": (180, 140, 90, 255), "gi_dark": (130, 95, 55, 255), "belt": (60, 40, 25, 255), "accent": (74, 222, 128, 255), "headband": None, "weapon": None},
    "c1_2": {"skin": (225, 180, 140, 255), "hair": (30, 45, 55, 255), "gi": (22, 101, 52, 255), "gi_dark": (14, 68, 35, 255), "belt": (234, 179, 8, 255), "accent": (52, 211, 153, 255), "headband": (250, 204, 21, 255), "weapon": None},
    "c1_3": {"skin": (210, 160, 120, 255), "hair": (20, 20, 25, 255), "gi": (38, 38, 46, 255), "gi_dark": (20, 20, 26, 255), "belt": (245, 158, 11, 255), "accent": (251, 146, 60, 255), "headband": (245, 158, 11, 255), "weapon": None},
    "c1_4": {"skin": (220, 185, 155, 255), "hair": (220, 225, 235, 255), "gi": (120, 53, 15, 255), "gi_dark": (78, 35, 10, 255), "belt": (253, 224, 71, 255), "accent": (245, 158, 11, 255), "headband": None, "weapon": "katana"},
    # Chuong 2: Hien dai
    "c2_1": {"skin": (235, 190, 150, 255), "hair": (35, 55, 120, 255), "gi": (51, 65, 85, 255), "gi_dark": (30, 41, 59, 255), "belt": (56, 189, 248, 255), "accent": (56, 189, 248, 255), "headband": (56, 189, 248, 255), "weapon": None},
    "c2_2": {"skin": (215, 165, 125, 255), "hair": (190, 40, 40, 255), "gi": (153, 27, 27, 255), "gi_dark": (100, 15, 15, 255), "belt": (251, 191, 36, 255), "accent": (249, 115, 22, 255), "headband": None, "weapon": None},
    "c2_3": {"skin": (195, 155, 125, 255), "hair": (40, 40, 48, 255), "gi": (71, 85, 105, 255), "gi_dark": (45, 55, 72, 255), "belt": (234, 179, 8, 255), "accent": (250, 204, 21, 255), "headband": None, "weapon": None},
    "c2_4": {"skin": (220, 205, 215, 255), "hair": (25, 25, 45, 255), "gi": (45, 35, 75, 255), "gi_dark": (25, 20, 48, 255), "belt": (225, 29, 72, 255), "accent": (244, 63, 94, 255), "headband": (244, 63, 94, 255), "weapon": "katana"},
    # Chuong 3: The gioi
    "c3_1": {"skin": (210, 165, 130, 255), "hair": (90, 55, 30, 255), "gi": (161, 98, 7, 255), "gi_dark": (113, 63, 18, 255), "belt": (220, 38, 38, 255), "accent": (250, 204, 21, 255), "headband": (250, 204, 21, 255), "weapon": None},
    "c3_2": {"skin": (225, 200, 200, 255), "hair": (20, 20, 30, 255), "gi": (127, 29, 29, 255), "gi_dark": (75, 15, 15, 255), "belt": (248, 113, 113, 255), "accent": (239, 68, 68, 255), "headband": (239, 68, 68, 255), "weapon": "katana"},
    "c3_3": {"skin": (230, 235, 245, 255), "hair": (186, 230, 253, 255), "gi": (14, 116, 144, 255), "gi_dark": (8, 75, 95, 255), "belt": (224, 242, 254, 255), "accent": (34, 211, 238, 255), "headband": (224, 242, 254, 255), "weapon": None},
    "c3_4": {"skin": (165, 150, 175, 255), "hair": (245, 245, 255, 255), "gi": (35, 15, 55, 255), "gi_dark": (18, 8, 32, 255), "belt": (192, 132, 252, 255), "accent": (168, 85, 247, 255), "headband": (250, 204, 21, 255), "weapon": "greatsword"},
}


def draw_pixel_rect(draw, x, y, w, h, color, outline=(12, 12, 18, 255)):
    draw.rectangle([x, y, x + w - 1, y + h - 1], fill=color, outline=outline)


def draw_fighter_frame(pal, state_idx, frame_idx):
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    state = STATES[state_idx]

    bob = 0
    if state == "idle":
        bob = 1 if frame_idx in (1, 2) else 0
    elif state == "walk":
        bob = -1 if frame_idx in (1, 3) else 0
    elif state == "block":
        bob = 2
    elif state == "hit":
        bob = 1

    cx = 15
    if state == "hit":
        cx -= 2
    elif state == "special" and frame_idx >= 1:
        cx += 2

    if state == "ko":
        draw_pixel_rect(d, 4, 25, 10, 5, pal["gi_dark"])
        draw_pixel_rect(d, 13, 24, 9, 6, pal["gi"])
        draw_pixel_rect(d, 22, 23, 6, 6, pal["skin"])
        draw_pixel_rect(d, 24, 22, 5, 2, pal["hair"])
        return img.resize((64, 64), Image.NEAREST)

    leg_l_x, leg_r_x = cx - 4, cx + 1
    leg_l_y, leg_r_y = 21 + bob, 21 + bob
    if state == "walk":
        offset = [-2, 0, 2, 0][frame_idx]
        leg_l_x += offset
        leg_r_x -= offset
    if state == "kick" and frame_idx in (1, 2):
        draw_pixel_rect(d, cx - 3, 21 + bob, 3, 9 - bob, pal["gi_dark"])
        draw_pixel_rect(d, cx + 1, 16, 10, 3, pal["gi"])
        draw_pixel_rect(d, cx + 10, 15, 3, 4, pal["skin"])
    else:
        draw_pixel_rect(d, leg_l_x, leg_l_y, 3, 9 - bob, pal["gi_dark"])
        draw_pixel_rect(d, leg_r_x, leg_r_y, 3, 9 - bob, pal["gi_dark"])
        draw_pixel_rect(d, leg_l_x, 29, 4, 2, pal["skin"])
        draw_pixel_rect(d, leg_r_x, 29, 4, 2, pal["skin"])

    draw_pixel_rect(d, cx - 4, 12 + bob, 8, 9, pal["gi"])
    d.rectangle([cx - 4, 19 + bob, cx + 3, 20 + bob], fill=pal["belt"])

    draw_pixel_rect(d, cx - 3, 4 + bob, 7, 8, pal["skin"])
    d.rectangle([cx - 3, 3 + bob, cx + 3, 5 + bob], fill=pal["hair"])
    d.point((cx + 2, 7 + bob), fill=(255, 255, 255, 255))
    d.point((cx + 3, 7 + bob), fill=pal["accent"])
    if pal["headband"]:
        d.rectangle([cx - 3, 5 + bob, cx + 3, 6 + bob], fill=pal["headband"])
        d.line([cx - 4, 6 + bob, cx - 6, 8 + bob], fill=pal["headband"])

    if state == "punch" and frame_idx in (1, 2):
        draw_pixel_rect(d, cx - 5, 13 + bob, 3, 5, pal["skin"])
        draw_pixel_rect(d, cx + 3, 13 + bob, 10, 3, pal["skin"])
        draw_pixel_rect(d, cx + 12, 12 + bob, 3, 4, pal["accent"])
    elif state == "block":
        draw_pixel_rect(d, cx + 2, 10 + bob, 3, 8, pal["skin"])
        d.line([cx + 5, 9 + bob, cx + 5, 20 + bob], fill=pal["accent"])
    elif state == "special":
        draw_pixel_rect(d, cx + 3, 11 + bob, 9, 4, pal["skin"])
        if frame_idx >= 1:
            d.ellipse([cx + 10, 8, cx + 16, 20], outline=pal["accent"], fill=pal["accent"])
    else:
        swing = 1 if (state == "walk" and frame_idx % 2 == 0) else 0
        draw_pixel_rect(d, cx - 5, 13 + bob + swing, 3, 6, pal["skin"])
        draw_pixel_rect(d, cx + 3, 13 + bob - swing, 3, 6, pal["skin"])

    if pal["weapon"] == "katana" and state != "ko":
        if state in ("punch", "special") and frame_idx in (1, 2):
            d.line([cx + 6, 13 + bob, cx + 16, 10 + bob], fill=(225, 235, 245, 255))
        else:
            d.line([cx + 4, 15 + bob, cx + 10, 7 + bob], fill=(225, 235, 245, 255))
    elif pal["weapon"] == "greatsword" and state != "ko":
        if state in ("punch", "special") and frame_idx in (1, 2):
            d.rectangle([cx + 6, 12 + bob, cx + 16, 14 + bob], fill=pal["accent"])
        else:
            d.rectangle([cx + 4, 6 + bob, cx + 6, 16 + bob], fill=pal["accent"])

    return img.resize((64, 64), Image.NEAREST)


def generate_sprites_and_portraits():
    for name, pal in CHARACTERS_PALETTE.items():
        sheet = Image.new("RGBA", (256, 512), (0, 0, 0, 0))
        for r in range(8):
            for c in range(4):
                cell = draw_fighter_frame(pal, r, c)
                sheet.paste(cell, (c * 64, r * 64))
        sheet.save(os.path.join(ASSETS_DIR, "sprites", f"{name}_sheet.png"))

        port = Image.new("RGBA", (32, 32), (18, 20, 32, 255))
        pd = ImageDraw.Draw(port)
        pd.rectangle([0, 0, 31, 31], outline=pal["accent"])
        pd.rectangle([2, 2, 29, 29], fill=(28, 32, 48, 255))
        draw_pixel_rect(pd, 7, 21, 18, 10, pal["gi"])
        draw_pixel_rect(pd, 9, 7, 14, 14, pal["skin"])
        pd.rectangle([9, 5, 22, 9], fill=pal["hair"])
        if pal["headband"]:
            pd.rectangle([9, 9, 22, 11], fill=pal["headband"])
        pd.rectangle([12, 13, 14, 14], fill=(255, 255, 255, 255))
        pd.rectangle([18, 13, 20, 14], fill=pal["accent"])
        port.resize((128, 128), Image.NEAREST).save(os.path.join(ASSETS_DIR, "portraits", f"portrait_{name}.png"))


# 12 Distinct Arena Backgrounds across 3 Cities (Classic -> Modern -> World)
ARENA_THEMES = [
    # Chuong 1: Thanh pho Co dien
    ("bg_c1_1.png", (38, 24, 18), (95, 58, 32), (253, 224, 71), (72, 52, 36), "bamboo"),
    ("bg_c1_2.png", (18, 28, 42), (55, 88, 115), (254, 240, 138), (58, 62, 74), "bridge"),
    ("bg_c1_3.png", (32, 16, 16), (110, 42, 34), (245, 158, 11), (62, 38, 28), "dojo"),
    ("bg_c1_4.png", (25, 15, 28), (130, 52, 42), (251, 191, 36), (52, 44, 48), "gate"),
    # Chuong 2: Thanh pho Hien dai
    ("bg_c2_1.png", (12, 18, 32), (24, 44, 72), (56, 189, 248), (38, 44, 56), "subway"),
    ("bg_c2_2.png", (14, 14, 34), (36, 42, 90), (34, 211, 238), (28, 30, 44), "city"),
    ("bg_c2_3.png", (20, 26, 28), (42, 56, 62), (234, 179, 8), (34, 38, 44), "factory"),
    ("bg_c2_4.png", (16, 12, 36), (55, 28, 86), (244, 63, 94), (30, 34, 52), "rooftop"),
    # Chuong 3: Dau truong The gioi
    ("bg_c3_1.png", (48, 24, 18), (135, 62, 32), (245, 158, 11), (78, 58, 42), "colosseum"),
    ("bg_c3_2.png", (28, 6, 14), (110, 18, 32), (239, 68, 68), (36, 16, 22), "torii"),
    ("bg_c3_3.png", (14, 28, 48), (56, 110, 155), (224, 242, 254), (186, 210, 230), "snow"),
    ("bg_c3_4.png", (14, 6, 26), (58, 18, 92), (168, 85, 247), (24, 12, 38), "throne"),
]


def generate_backgrounds():
    W, H = 480, 270
    rng = random.Random(101)
    for fname, top_c, bot_c, accent, floor_c, style in ARENA_THEMES:
        img = Image.new("RGB", (W, H), top_c)
        d = ImageDraw.Draw(img)
        for y in range(185):
            t = y / 185.0
            c = tuple(int(top_c[i] * (1 - t) + bot_c[i] * t) for i in range(3))
            d.line([(0, y), (W, y)], fill=c)

        # Sun / Moon disc
        d.ellipse([195, 35, 285, 125], fill=accent)

        if style in ("bamboo", "dojo"):
            for bx in range(20, W, 55):
                d.rectangle([bx, 0, bx + 8, 185], fill=(18, 24, 18))
        elif style in ("bridge", "gate", "colosseum"):
            for px in [40, 140, 310, 410]:
                d.rectangle([px, 45, px + 26, 185], fill=(42, 32, 28))
                d.rectangle([px - 4, 40, px + 30, 50], fill=(70, 54, 46))
        elif style in ("city", "rooftop", "subway"):
            for bx in range(0, W, 40):
                bh = rng.randint(55, 135)
                d.rectangle([bx, 185 - bh, bx + 36, 185], fill=(18, 22, 42))
                for wy in range(185 - bh + 8, 175, 14):
                    for wx in range(bx + 6, bx + 30, 10):
                        if rng.random() > 0.4:
                            d.rectangle([wx, wy, wx + 4, wy + 6], fill=accent)
        elif style == "factory":
            for gx in range(25, W, 85):
                d.rectangle([gx, 0, gx + 14, 185], fill=(38, 46, 52))
            d.rectangle([0, 40, W, 54], fill=(52, 62, 68))
        elif style == "torii":
            d.rectangle([130, 35, 148, 185], fill=(20, 8, 12))
            d.rectangle([332, 35, 350, 185], fill=(20, 8, 12))
            d.rectangle([105, 30, 375, 46], fill=(20, 8, 12))
            d.rectangle([120, 62, 360, 74], fill=(20, 8, 12))
        elif style == "snow":
            d.polygon([(0, 185), (120, 65), (240, 185)], fill=(38, 62, 88))
            d.polygon([(180, 185), (320, 55), (480, 185)], fill=(28, 48, 72))
        elif style == "throne":
            for sx in [35, 95, 365, 425]:
                d.polygon([(sx, 185), (sx + 16, 65), (sx + 32, 185)], fill=(28, 12, 46))
            d.rectangle([200, 95, 280, 185], fill=(32, 16, 54), outline=accent)

        d.rectangle([0, 185, W, H], fill=floor_c)
        d.line([(0, 185), (W, 185)], fill=accent, width=2)
        for gx in range(0, W, 36):
            d.line([(gx, 185), (gx - 24, H)], fill=top_c)

        img.resize((960, 540), Image.NEAREST).save(os.path.join(ASSETS_DIR, "backgrounds", fname))


def generate_ui_assets():
    logo = Image.new("RGBA", (420, 90), (0, 0, 0, 0))
    d = ImageDraw.Draw(logo)
    d.rectangle([4, 4, 415, 85], fill=(15, 18, 32, 220), outline=(245, 158, 11, 255), width=4)
    d.rectangle([10, 10, 409, 79], outline=(34, 211, 238, 180), width=2)
    logo.save(os.path.join(ASSETS_DIR, "ui", "logo_frame.png"))

    for name, bg, border in [
        ("btn_normal.png", (24, 30, 52, 240), (148, 163, 184, 255)),
        ("btn_hover.png", (180, 83, 9, 245), (253, 224, 71, 255)),
    ]:
        btn = Image.new("RGBA", (260, 52), (0, 0, 0, 0))
        bd = ImageDraw.Draw(btn)
        bd.rectangle([2, 2, 257, 49], fill=bg, outline=border, width=3)
        btn.save(os.path.join(ASSETS_DIR, "ui", name))

    hp = Image.new("RGBA", (380, 28), (15, 23, 42, 0))
    hd = ImageDraw.Draw(hp)
    hd.rectangle([0, 0, 379, 27], outline=(248, 250, 252, 255), width=3)
    hp.save(os.path.join(ASSETS_DIR, "ui", "hp_frame.png"))

    en = Image.new("RGBA", (300, 14), (15, 23, 42, 0))
    ed = ImageDraw.Draw(en)
    ed.rectangle([0, 0, 299, 13], outline=(250, 204, 21, 255), width=2)
    en.save(os.path.join(ASSETS_DIR, "ui", "energy_frame.png"))


def save_wav(filename, samples, sr=22050):
    path = os.path.join(ASSETS_DIR, "audio", filename)
    samples = np.clip(samples, -1.0, 1.0)
    pcm = (samples * 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def generate_audio():
    sr = 22050
    t = np.linspace(0, 0.14, int(sr * 0.14), False)
    save_wav("sfx_punch.wav", np.sin(2 * np.pi * np.linspace(220, 55, len(t)) * t) * np.exp(-t * 22) * 0.8, sr)
    t = np.linspace(0, 0.2, int(sr * 0.2), False)
    save_wav("sfx_kick.wav", np.sin(2 * np.pi * np.linspace(300, 45, len(t)) * t) * np.exp(-t * 16) * 0.9, sr)
    t = np.linspace(0, 0.1, int(sr * 0.1), False)
    save_wav("sfx_block.wav", np.sign(np.sin(2 * np.pi * 520 * t)) * np.exp(-t * 25) * 0.5, sr)
    t = np.linspace(0, 0.45, int(sr * 0.45), False)
    save_wav("sfx_special.wav", np.sin(2 * np.pi * np.linspace(180, 680, len(t)) * t) * np.exp(-t * 5) * 0.75, sr)
    t = np.linspace(0, 0.65, int(sr * 0.65), False)
    save_wav("sfx_ko.wav", np.sin(2 * np.pi * np.linspace(240, 48, len(t)) * t) * np.exp(-t * 4) * 0.85, sr)

    win = np.concatenate([np.sin(2 * np.pi * f * np.linspace(0, 0.15, int(sr * 0.15), False)) * 0.5 for f in [523.25, 659.25, 783.99, 1046.5]])
    save_wav("sfx_victory.wav", win, sr)
    lose = np.concatenate([np.sin(2 * np.pi * f * np.linspace(0, 0.2, int(sr * 0.2), False)) * 0.5 for f in [392.0, 349.23, 311.13, 261.63]])
    save_wav("sfx_defeat.wav", lose, sr)

    menu_notes = [220, 261.6, 329.6, 261.6, 246.9, 293.7, 349.2, 293.7] * 2
    save_wav("bgm_menu.wav", np.concatenate([np.sin(2 * np.pi * f * np.linspace(0, 0.25, int(sr * 0.25), False)) * 0.22 for f in menu_notes]), sr)
    bat_notes = [110, 110, 130.8, 146.8, 110, 110, 164.8, 146.8] * 2
    save_wav("bgm_battle.wav", np.concatenate([np.sign(np.sin(2 * np.pi * f * np.linspace(0, 0.2, int(sr * 0.2), False))) * 0.16 for f in bat_notes]), sr)


def main():
    generate_sprites_and_portraits()
    generate_backgrounds()
    generate_ui_assets()
    generate_audio()
    print("Generated 13 characters & 12 arena backgrounds successfully!")


if __name__ == "__main__":
    main()
