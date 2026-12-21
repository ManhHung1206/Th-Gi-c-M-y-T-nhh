import os
import pygame
from config import ASSETS_DIR, SCREEN_W, SCREEN_H


class AssetsManager:
    def __init__(self):
        self.sprites = {}
        self.extra_sprites = {}
        self.portraits = {}
        self.cutins = {}
        self.vfx = {}
        self.story_images = {}
        self.backgrounds = {}
        self.ui = {}
        self.sfx = {}
        self.bgm_paths = {}
        self.fonts = {}
        self.sfx_volume = 0.7
        self.bgm_volume = 0.4
        self.loaded = False

    def load_all(self):
        if self.loaded:
            return

        # Nạp trực tiếp file TTF NotoSans nhúng sẵn -> 100% không lỗi font tiếng Việt có dấu
        font_reg = os.path.join(ASSETS_DIR, "fonts", "NotoSans-Regular.ttf")
        font_bold = os.path.join(ASSETS_DIR, "fonts", "NotoSans-Bold.ttf")
        if os.path.exists(font_bold) and os.path.exists(font_reg):
            self.fonts = {
                "title": pygame.font.Font(font_bold, 34),
                "h1": pygame.font.Font(font_bold, 24),
                "h2": pygame.font.Font(font_bold, 18),
                "body": pygame.font.Font(font_reg, 15),
                "small": pygame.font.Font(font_reg, 13),
            }
        else:
            self.fonts = {
                "title": pygame.font.SysFont("arial", 34, bold=True),
                "h1": pygame.font.SysFont("arial", 24, bold=True),
                "h2": pygame.font.SysFont("arial", 18, bold=True),
                "body": pygame.font.SysFont("arial", 15),
                "small": pygame.font.SysFont("arial", 13),
            }

        sprite_dir = os.path.join(ASSETS_DIR, "sprites")
        for fname in os.listdir(sprite_dir):
            if fname.endswith("_extra_sheet.png"):
                char_id = fname.replace("_extra_sheet.png", "")
                sheet = pygame.image.load(os.path.join(sprite_dir, fname)).convert_alpha()
                sw, sh = sheet.get_size()
                cw, ch = sw // 4, sh // 4
                eframes = []
                for r in range(4):
                    row_f = [pygame.transform.smoothscale(sheet.subsurface(pygame.Rect(c * cw, r * ch, cw, ch)), (150, 200)) for c in range(4)]
                    eframes.append(row_f)
                self.extra_sprites[char_id] = eframes
            elif fname.endswith("_sheet.png"):
                char_id = fname.replace("_sheet.png", "")
                sheet = pygame.image.load(os.path.join(sprite_dir, fname)).convert_alpha()
                sw, sh = sheet.get_size()
                cols = 4
                rows = 4 if (sw >= 512 and sh >= 512) else 8
                cw, ch = sw // cols, sh // rows
                target_size = (150, 200) if rows == 4 else (150, 150)
                frames = []
                for r in range(rows):
                    row_frames = []
                    for c in range(cols):
                        sub = sheet.subsurface(pygame.Rect(c * cw, r * ch, cw, ch))
                        scaled = pygame.transform.smoothscale(sub, target_size)
                        row_frames.append(scaled)
                    frames.append(row_frames)
                self.sprites[char_id] = frames

        port_dir = os.path.join(ASSETS_DIR, "portraits")
        for fname in os.listdir(port_dir):
            if fname.startswith("portrait_") and fname.endswith(".png"):
                char_id = fname.replace("portrait_", "").replace(".png", "")
                img = pygame.image.load(os.path.join(port_dir, fname)).convert_alpha()
                self.portraits[char_id] = img

        bg_dir = os.path.join(ASSETS_DIR, "backgrounds")
        for fname in sorted(os.listdir(bg_dir)):
            if fname.endswith(".png"):
                img = pygame.image.load(os.path.join(bg_dir, fname)).convert()
                iw, ih = img.get_size()
                scale_h = SCREEN_H
                scale_w = max(SCREEN_W, int(round(iw * (scale_h / max(1, ih)))))
                img = pygame.transform.smoothscale(img, (scale_w, scale_h))
                self.backgrounds[fname] = img

        ui_dir = os.path.join(ASSETS_DIR, "ui")
        for fname in os.listdir(ui_dir):
            if fname.endswith(".png"):
                key = fname.replace(".png", "")
                self.ui[key] = pygame.image.load(os.path.join(ui_dir, fname)).convert_alpha()

        audio_dir = os.path.join(ASSETS_DIR, "audio")
        if pygame.mixer.get_init():
            for fname in os.listdir(audio_dir):
                path = os.path.join(audio_dir, fname)
                if fname.startswith("sfx_") and fname.endswith(".wav"):
                    key = fname.replace("sfx_", "").replace(".wav", "")
                    self.sfx[key] = pygame.mixer.Sound(path)
                elif fname.startswith("bgm_") and fname.endswith(".wav"):
                    key = fname.replace("bgm_", "").replace(".wav", "")
                    self.bgm_paths[key] = path


        cutin_dir = os.path.join(ASSETS_DIR, "cutins")
        if os.path.isdir(cutin_dir):
            for fname in os.listdir(cutin_dir):
                if fname.startswith("cutin_") and fname.endswith(".png"):
                    char_id = fname.replace("cutin_", "").replace(".png", "")
                    self.cutins[char_id] = pygame.image.load(os.path.join(cutin_dir, fname)).convert_alpha()


        vfx_dir = os.path.join(ASSETS_DIR, "vfx")
        if os.path.isdir(vfx_dir):
            for fname in os.listdir(vfx_dir):
                if fname.startswith("vfx_") and fname.endswith(".png"):
                    char_id = fname.replace("vfx_", "").replace(".png", "")
                    self.vfx[char_id] = pygame.image.load(os.path.join(vfx_dir, fname)).convert_alpha()
            aliases = {"ryu": "kaito", "ai_kenji": "c1_1", "ai_ryuji": "c1_3", "ai_akira": "c2_4", "boss_kurogane": "c3_4"}
            for alias, target in aliases.items():
                if target in self.vfx and alias not in self.vfx:
                    self.vfx[alias] = self.vfx[target]


        story_dir = os.path.join(ASSETS_DIR, "story")
        if os.path.isdir(story_dir):
            for fname in os.listdir(story_dir):
                if fname.endswith(".png"):
                    self.story_images[fname] = pygame.image.load(os.path.join(story_dir, fname)).convert()

        self.loaded = True

    def play_sfx(self, name, volume=None, enabled=True):
        if not enabled:
            return
        snd = self.sfx.get(name)
        if snd:
            snd.set_volume(self.sfx_volume if volume is None else volume)
            snd.play()

    def set_bgm_volume(self, volume):
        if pygame.mixer.get_init():
            try:
                pygame.mixer.music.set_volume(max(0.0, min(1.0, volume)))
            except pygame.error:
                pass

    def play_bgm(self, name, volume=None, enabled=True):
        if not pygame.mixer.get_init():
            return
        if not enabled:
            pygame.mixer.music.stop()
            return
        path = self.bgm_paths.get(name)
        if path and os.path.exists(path):
            try:
                pygame.mixer.music.load(path)
                pygame.mixer.music.set_volume(self.bgm_volume if volume is None else volume)
                pygame.mixer.music.play(-1)
            except pygame.error:
                pass
