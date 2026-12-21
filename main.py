import random
import os
import json
import sys
import pygame

from config import (
    ENDING_CUTSCENE,
    SCREEN_W, SCREEN_H, FPS, ROUND_TIME, SAVE_FILE,
    PLAYER_CONFIG, DUMMY_CONFIG, STAGES, ALL_BACKGROUNDS,
    C_CYAN, C_GOLD, C_YELLOW, C_WHITE, C_PURPLE
)
from assets_loader import AssetsManager
from effects import EffectsManager
from pose_controller import PoseController
from fighter import Fighter
from ai_controller import AIController
from arena2d import Arena2D
import ui_screens as ui


class GameApp:
    def __init__(self):
        pygame.init()
        try:
            pygame.mixer.init()
        except pygame.error:
            pass

        self.is_fullscreen = True
        try:
            self.screen = pygame.display.set_mode((SCREEN_W, SCREEN_H), pygame.FULLSCREEN | pygame.SCALED)
        except pygame.error:
            self.is_fullscreen = False
            self.screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
        pygame.display.set_caption("Vua Đấu Trường - Cốt Truyện 5 Màn (YOLO + MediaPipe)")
        self.clock = pygame.time.Clock()

        self.assets = AssetsManager()
        self.assets.load_all()
        self.effects = EffectsManager()
        self.arena = Arena2D(self.assets)
        self.pose_ctrl = PoseController()
        self.pose_ctrl.start()

        self.settings = {"bgm": True, "sfx": True, "bgm_vol": 0.4, "sfx_vol": 0.7}
        self.state = "MAIN_MENU"

        self.stage_idx = 0
        self.max_unlocked = 0
        self._load_progress()

        self.cutscene_idx = 0
        self.cutscene_char_pos = 0.0
        self.cutscene_timer = 0.0
        self.stage_notice = ""
        self.stage_notice_timer = 0.0

        self.is_training = False
        self.training_bg_idx = 0
        self.dummy_heal_timer = 0.0
        self.p1 = None
        self.p2 = None
        self.ai_ctrl = None
        self.p1_wins = 0
        self.p2_wins = 0
        self.round_num = 1
        self.timer = float(ROUND_TIME)
        self.banner_text = ""
        self.banner_timer = 0.0
        self.round_end_timer = 0.0
        self.round_end_p1_won = True
        self.versus_timer = 3.0
        self.combo = 0
        self.combo_timer = 0.0
        self.match_stats = {"time": 0.0, "max_combo": 0, "dmg_dealt": 0, "rank": "S"}
        self.last_match_won = True

        self.assets.play_bgm("menu", enabled=self.settings["bgm"])
        self._build_buttons()

    def _toggle_fullscreen(self):
        self.is_fullscreen = not self.is_fullscreen
        try:
            flags = (pygame.FULLSCREEN | pygame.SCALED) if self.is_fullscreen else 0
            self.screen = pygame.display.set_mode((SCREEN_W, SCREEN_H), flags)
        except pygame.error:
            self.is_fullscreen = False
            self.screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))

    def _load_progress(self):
        if os.path.exists(SAVE_FILE):
            try:
                with open(SAVE_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                self.stage_idx = max(0, min(len(STAGES) - 1, int(data.get("stage_idx", 0))))
                self.max_unlocked = max(self.stage_idx, min(len(STAGES) - 1, int(data.get("max_unlocked", self.stage_idx))))
                return
            except Exception:
                pass
        self.stage_idx = 0
        self.max_unlocked = 0

    def _save_progress(self):
        try:
            with open(SAVE_FILE, "w", encoding="utf-8") as f:
                json.dump({"stage_idx": self.stage_idx, "max_unlocked": self.max_unlocked}, f)
        except Exception:
            pass

    def _get_save_label(self):
        st = STAGES[self.stage_idx]
        return f"Màn {st['stage_num']}/5 ({self.max_unlocked + 1}/5 đã mở)"

    def _build_buttons(self):
        cx = SCREEN_W // 2
        self.stage_buttons = [
            ui.Button((85, 102 + i * 68, 790, 62), "", f"SELECT_STAGE_{i}")
            for i in range(len(STAGES))
        ]
        self.stage_back_btn = ui.Button((cx - 120, 474, 240, 46), "QUAY LẠI", "GOTO_MENU")

        self.buttons = {
            "MAIN_MENU": [
                ui.Button((cx - 135, 124, 270, 48), "CHƠI MỚI", "NEW_GAME"),
                ui.Button((cx - 135, 182, 270, 48), "TIẾP TỤC", "CONTINUE_GAME"),
                ui.Button((cx - 135, 240, 270, 48), "ĐẤU TẬP", "START_TRAINING"),
                ui.Button((cx - 135, 298, 270, 48), "HƯỚNG DẪN", "GOTO_TUTORIAL"),
                ui.Button((cx - 135, 356, 270, 48), "CÀI ĐẶT", "GOTO_SETTINGS"),
                ui.Button((cx - 135, 414, 270, 48), "THOÁT (Q)", "QUIT"),
            ],
            "PAUSE": [
                ui.Button((cx - 135, 185, 270, 48), "TIẾP TỤC", "RESUME"),
                ui.Button((cx - 135, 245, 270, 48), "CHƠI LẠI TRẬN", "REMATCH"),
                ui.Button((cx - 135, 305, 270, 48), "CÀI ĐẶT", "GOTO_SETTINGS_PAUSE"),
                ui.Button((cx - 135, 365, 270, 48), "MENU CHÍNH", "GOTO_MENU"),
            ],
            "TUTORIAL": [
                ui.Button((cx - 120, 450, 240, 50), "QUAY LẠI", "GOTO_MENU"),
            ],
            "OUTCOME": [
                ui.Button((cx - 135, 325, 270, 52), "XEM KẾT QUẢ", "GOTO_RESULTS"),
            ],
            "RESULTS": [
                ui.Button((cx - 270, 415, 240, 52), "CHƠI LẠI", "REMATCH"),
                ui.Button((cx + 30, 415, 240, 52), "MÀN TIẾP / MENU", "NEXT_OR_MENU"),
            ],
            "SETTINGS": [
                ui.Button((596, 138, 48, 34), "-", "BGM_DOWN"),
                ui.Button((650, 138, 48, 34), "+", "BGM_UP"),
                ui.Button((704, 138, 96, 34), "BẬT/TẮT", "TOGGLE_BGM"),
                ui.Button((596, 204, 48, 34), "-", "SFX_DOWN"),
                ui.Button((650, 204, 48, 34), "+", "SFX_UP"),
                ui.Button((704, 204, 96, 34), "BẬT/TẮT", "TOGGLE_SFX"),
                ui.Button((cx - 150, 338, 300, 46), "BẬT / TẮT CAMERA AI", "TOGGLE_CAM"),
                ui.Button((cx - 120, 405, 240, 48), "QUAY LẠI", "BACK_FROM_SETTINGS"),
            ],
        }
        self._settings_return = "MAIN_MENU"

    def _start_cutscene_or_versus(self):
        self.is_training = False
        st = STAGES[self.stage_idx]
        self.arena.set_theme(st["theme"], st.get("bg"))
        if st.get("cutscene"):
            self.cutscene_idx = 0
            self.cutscene_char_pos = 0.0
            self.cutscene_timer = 0.0
            self.state = "CUTSCENE"
        else:
            self.versus_timer = 3.0
            self.state = "VERSUS"

    def _start_training(self):
        self.effects.clear()
        self.round_end_timer = 0.0
        self.is_training = True
        self.arena.set_theme(DUMMY_CONFIG["theme"], ALL_BACKGROUNDS[self.training_bg_idx])
        self.p1 = Fighter(PLAYER_CONFIG, 240, facing=1, is_player=True)
        self.p1.energy = 100.0
        self.p2 = Fighter(DUMMY_CONFIG, 700, facing=-1, is_player=False)
        self.ai_ctrl = None
        self.dummy_heal_timer = 0.0
        self.combo = 0
        self.combo_timer = 0.0
        self.banner_text = ""
        self.banner_timer = 0.0
        self.round_end_timer = 0.0
        self.round_end_p1_won = True
        self.assets.play_bgm("battle", enabled=self.settings["bgm"])
        self.state = "GAMEPLAY"

    def _start_match(self):
        if self.is_training:
            self._start_training()
            return
        self.p1_wins = 0
        self.p2_wins = 0
        self.round_num = 1
        self.match_stats = {"time": 0.0, "max_combo": 0, "dmg_dealt": 0, "rank": "S"}
        self.assets.play_bgm("battle", enabled=self.settings["bgm"])
        self._setup_round()
        self.state = "GAMEPLAY"

    def _setup_round(self):
        self.effects.clear()
        self.round_end_timer = 0.0
        st_cfg = STAGES[self.stage_idx]
        self.arena.set_theme(st_cfg["theme"], st_cfg.get("bg"))
        self.p1 = Fighter(PLAYER_CONFIG, 240, facing=1, is_player=True)
        self.p2 = Fighter(st_cfg, 720, facing=-1, is_player=False)
        self.p2.is_boss = (self.stage_idx == len(STAGES) - 1)
        self.ai_ctrl = AIController(st_cfg["aggro"], st_cfg["block"])
        self.timer = float(ROUND_TIME)
        self.combo = 0
        self.combo_timer = 0.0
        self.banner_text = f"Hiệp {self.round_num} - Bắt đầu!"
        self.banner_timer = 1.4

    def _handle_action(self, action):
        if action == "QUIT":
            self.pose_ctrl.stop()
            pygame.quit()
            sys.exit()
        elif action == "GOTO_MENU":
            self.is_training = False
            self.assets.play_bgm("menu", enabled=self.settings["bgm"])
            self.state = "MAIN_MENU"
        elif action == "NEW_GAME":
            self.stage_idx = 0
            self.max_unlocked = 0
            self._save_progress()
            self.stage_notice = ""
            self.state = "STAGE_SELECT"
        elif action == "CONTINUE_GAME":
            self._load_progress()
            self.stage_notice = ""
            self.state = "STAGE_SELECT"
        elif action == "GOTO_STAGE_SELECT":
            self.stage_notice = ""
            self.state = "STAGE_SELECT"
        elif action.startswith("SELECT_STAGE_"):
            idx = int(action.replace("SELECT_STAGE_", ""))
            if idx <= self.max_unlocked:
                self.stage_idx = idx
                self._save_progress()
                self._start_cutscene_or_versus()
            else:
                self.stage_notice = f"Màn {idx + 1} đang bị khóa! Hãy chiến thắng Màn {idx} trước."
                self.stage_notice_timer = 2.0
        elif action == "START_TRAINING":
            self._start_training()
        elif action == "GOTO_TUTORIAL":
            self.state = "TUTORIAL"
        elif action == "GOTO_SETTINGS":
            self._settings_return = "MAIN_MENU"
            self.state = "SETTINGS"
        elif action == "GOTO_SETTINGS_PAUSE":
            self._settings_return = "PAUSE"
            self.state = "SETTINGS"
        elif action == "BACK_FROM_SETTINGS":
            self.state = self._settings_return
        elif action == "RESUME":
            self.state = "GAMEPLAY"
        elif action == "REMATCH":
            self._start_match()
        elif action == "GOTO_RESULTS":
            if self.last_match_won and self.stage_idx == len(STAGES) - 1 and ENDING_CUTSCENE:
                self.cutscene_idx = 0
                self.cutscene_char_pos = 0.0
                self.cutscene_timer = 0.0
                self.assets.play_bgm("menu", enabled=self.settings["bgm"])
                self.state = "ENDING_CUTSCENE"
            else:
                self.state = "RESULTS"
        elif action == "NEXT_OR_MENU":
            if self.last_match_won and self.stage_idx < len(STAGES) - 1:
                self.stage_idx += 1
                self._save_progress()
                self._start_cutscene_or_versus()
            else:
                self.assets.play_bgm("menu", enabled=self.settings["bgm"])
                self.state = "MAIN_MENU"
        elif action == "BGM_DOWN":
            self.settings["bgm_vol"] = max(0.0, round(self.settings["bgm_vol"] - 0.1, 2))
            self.settings["bgm"] = self.settings["bgm_vol"] > 0.0
            self.assets.bgm_volume = self.settings["bgm_vol"]
            self.assets.set_bgm_volume(self.settings["bgm_vol"] if self.settings["bgm"] else 0.0)
        elif action == "BGM_UP":
            if not self.settings["bgm"]:
                self.settings["bgm"] = True
                self.assets.play_bgm("battle" if self._settings_return == "PAUSE" else "menu", enabled=True)
            self.settings["bgm_vol"] = min(1.0, round(self.settings["bgm_vol"] + 0.1, 2))
            self.assets.bgm_volume = self.settings["bgm_vol"]
            self.assets.set_bgm_volume(self.settings["bgm_vol"])
        elif action == "SFX_DOWN":
            self.settings["sfx_vol"] = max(0.0, round(self.settings["sfx_vol"] - 0.1, 2))
            self.settings["sfx"] = self.settings["sfx_vol"] > 0.0
            self.assets.sfx_volume = self.settings["sfx_vol"]
            if self.settings["sfx"]:
                self.assets.play_sfx("punch", enabled=True)
        elif action == "SFX_UP":
            self.settings["sfx"] = True
            self.settings["sfx_vol"] = min(1.0, round(self.settings["sfx_vol"] + 0.1, 2))
            self.assets.sfx_volume = self.settings["sfx_vol"]
            self.assets.play_sfx("punch", enabled=True)
        elif action == "TOGGLE_BGM":
            self.settings["bgm"] = not self.settings["bgm"]
            if self.settings["bgm"]:
                if self.settings["bgm_vol"] <= 0.0:
                    self.settings["bgm_vol"] = 0.4
                self.assets.bgm_volume = self.settings["bgm_vol"]
                self.assets.play_bgm("battle" if self._settings_return == "PAUSE" else "menu", enabled=True)
            else:
                self.assets.play_bgm("menu", enabled=False)
        elif action == "TOGGLE_SFX":
            self.settings["sfx"] = not self.settings["sfx"]
            if self.settings["sfx"]:
                if self.settings["sfx_vol"] <= 0.0:
                    self.settings["sfx_vol"] = 0.7
                self.assets.sfx_volume = self.settings["sfx_vol"]
                self.assets.play_sfx("punch", enabled=True)
        elif action == "TOGGLE_CAM":
            if self.pose_ctrl.enabled:
                self.pose_ctrl.auto_keep_on = False
                self.pose_ctrl.stop()
                self.pose_ctrl.status_text = "Camera AI: Đã tắt"
            else:
                self.pose_ctrl.auto_keep_on = True
                self.pose_ctrl.start()

    def _resolve_combat(self, attacker, defender):
        if attacker.hit_applied:
            return
        if attacker.check_hit(defender):
            attacker.hit_applied = True
            dmg = attacker.atk
            if attacker.state == "kick":
                dmg = int(dmg * 1.3)
            elif attacker.state == "special":
                dmg = int(dmg * 2.3)
            elif attacker.state == "hidden":
                dmg = int(dmg * 2.1)

            hx = (attacker.x + defender.x) * 0.5
            hy = defender.y - 80
            tx = defender.x
            ty = defender.y - 135

            blocked = (defender.state == "block" and attacker.state not in ("special", "hidden"))
            if blocked:
                dmg = max(1, int(dmg * 0.22))
                self.assets.play_sfx("block", enabled=self.settings["sfx"])
                self.effects.spawn_hit_sparks(hx, hy, C_WHITE, 10)
                self.effects.spawn_floating_text(tx, ty, f"Đỡ -{dmg}", C_WHITE)
            else:
                defender.state = "hit"
                defender.state_timer = 0.26
                if not defender.is_dummy:
                    push = 54 if attacker.state in ("special", "hidden") else 24
                    defender.x += attacker.facing * push
                is_heavy = attacker.state in ("special", "hidden")
                self.effects.trigger_shake(12 if is_heavy else 6, 0.22 if is_heavy else 0.14, hit_stop=0.05 if is_heavy else 0.0)
                self.effects.spawn_hit_sparks(hx, hy, attacker.color, 26 if is_heavy else 16)
                self.effects.spawn_floating_text(tx, ty, f"-{dmg}", C_YELLOW)

            defender.hp = max(0, defender.hp - dmg)
            if defender.is_dummy:
                self.dummy_heal_timer = 1.6
                if defender.hp <= 0:
                    defender.hp = defender.max_hp
            else:
                attacker.energy = min(100.0, attacker.energy + (8.0 if blocked else 22.0))
                defender.energy = min(100.0, defender.energy + 12.0)

            if attacker.is_player:
                self.match_stats["dmg_dealt"] += dmg
                if not blocked:
                    self.combo += 1
                    self.combo_timer = 1.7
                    self.match_stats["max_combo"] = max(self.match_stats["max_combo"], self.combo)

            if not self.is_training and defender.is_boss and not defender.boss_phase2 and 0 < defender.hp <= defender.max_hp * 0.5:
                defender.boss_phase2 = True
                defender.atk = int(defender.atk * 1.25)
                self.banner_text = "Trùm Cuối Cuồng Nộ!"
                self.banner_timer = 1.4
                self.effects.spawn_skill_burst(defender.x, defender.y - 80, C_PURPLE)

            if not self.is_training and defender.hp <= 0:
                self._on_round_over(p1_won=(defender is self.p2))

    def _on_round_over(self, p1_won):
        if self.round_end_timer > 0:
            return
        self.assets.play_sfx("ko", enabled=self.settings["sfx"])
        if p1_won:
            self.p2.state = "ko"
            self.p1.state = "victory"
            self.p1_wins += 1
            self.banner_text = "K.O. Bạn thắng hiệp!"
        else:
            self.p1.state = "ko"
            self.p2.state = "victory"
            self.p2_wins += 1
            self.banner_text = "K.O. Bạn thua hiệp!"
        self.banner_timer = 2.4
        self.round_end_timer = 2.4
        self.round_end_p1_won = p1_won

    def _finish_round_over(self):
        self.effects.clear()
        if self.p1_wins >= 2 or self.p2_wins >= 2:
            self.last_match_won = (self.p1_wins >= 2)
            if self.last_match_won and self.stage_idx + 1 > self.max_unlocked:
                self.max_unlocked = min(len(STAGES) - 1, self.stage_idx + 1)
                self._save_progress()
            t = self.match_stats["time"]
            mc = self.match_stats["max_combo"]
            self.match_stats["rank"] = "S" if (self.last_match_won and mc >= 5 and t < 55) else ("A" if self.last_match_won and self.p2_wins == 0 else ("B" if self.last_match_won else "C"))
            self.assets.play_sfx("victory" if self.last_match_won else "defeat", enabled=self.settings["sfx"])
            self.state = "VICTORY" if self.last_match_won else "DEFEAT"
        else:
            self.round_num += 1
            self._setup_round()

    def run(self):
        while True:
            dt = min(0.05, self.clock.tick(FPS) / 1000.0)
            mouse_pos = pygame.mouse.get_pos()
            st_cfg = STAGES[self.stage_idx]
            scenes = st_cfg.get("cutscene", [])

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self._handle_action("QUIT")

                if event.type == pygame.KEYDOWN and event.key == pygame.K_q:
                    self._handle_action("QUIT")
                if event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
                    self._toggle_fullscreen()

                if self.state == "CUTSCENE" and scenes and event.type == pygame.KEYDOWN:
                    full_len = len(scenes[self.cutscene_idx]["text"])
                    if event.key == pygame.K_RETURN:
                        self.versus_timer = 3.0
                        self.state = "VERSUS"
                    elif event.key == pygame.K_SPACE:
                        if self.cutscene_char_pos < full_len:
                            self.cutscene_char_pos = float(full_len)
                        else:
                            self.cutscene_idx += 1
                            self.cutscene_char_pos = 0.0
                            self.cutscene_timer = 0.0
                            if self.cutscene_idx >= len(scenes):
                                self.versus_timer = 3.0
                                self.state = "VERSUS"

                elif self.state == "ENDING_CUTSCENE" and ENDING_CUTSCENE and event.type == pygame.KEYDOWN:
                    full_len = len(ENDING_CUTSCENE[self.cutscene_idx]["text"])
                    if event.key == pygame.K_RETURN:
                        self.state = "RESULTS"
                    elif event.key == pygame.K_SPACE:
                        if self.cutscene_char_pos < full_len:
                            self.cutscene_char_pos = float(full_len)
                        else:
                            self.cutscene_idx += 1
                            self.cutscene_char_pos = 0.0
                            self.cutscene_timer = 0.0
                            if self.cutscene_idx >= len(ENDING_CUTSCENE):
                                self.state = "RESULTS"

                elif self.state == "VERSUS" and event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    self._start_match()

                elif self.state == "GAMEPLAY" and event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.state = "PAUSE"
                    elif self.is_training and event.key == pygame.K_r:
                        self.p2.hp = self.p2.max_hp
                        self.p1.energy = 100.0
                    elif self.is_training and event.key == pygame.K_b:
                        self.training_bg_idx = (self.training_bg_idx + 1) % len(ALL_BACKGROUNDS)
                        self.arena.set_background(ALL_BACKGROUNDS[self.training_bg_idx])
                    elif self.banner_timer <= 0 and self.round_end_timer <= 0:
                        if event.key == pygame.K_j:
                            self.p1.trigger_attack("punch", self.assets, self.effects, self.settings["sfx"])
                        elif event.key == pygame.K_k:
                            self.p1.trigger_attack("kick", self.assets, self.effects, self.settings["sfx"])
                        elif event.key == pygame.K_h:
                            self.p1.trigger_attack("hidden", self.assets, self.effects, self.settings["sfx"])
                        elif event.key == pygame.K_l:
                            self.p1.trigger_attack("special", self.assets, self.effects, self.settings["sfx"])
                        elif event.key == pygame.K_w:
                            self.p1.jump(self.effects)

                if self.state == "SETTINGS" and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    mx, my = mouse_pos
                    if 168 <= mx <= 578 and 146 <= my <= 172:
                        val = round(max(0.0, min(1.0, (mx - 168) / 410.0)), 2)
                        was_off = not self.settings["bgm"]
                        self.settings["bgm_vol"] = val
                        self.settings["bgm"] = val > 0.0
                        self.assets.bgm_volume = val
                        if self.settings["bgm"] and was_off:
                            self.assets.play_bgm("battle" if self._settings_return == "PAUSE" else "menu", enabled=True)
                        else:
                            self.assets.set_bgm_volume(val)
                    elif 168 <= mx <= 578 and 212 <= my <= 238:
                        val = round(max(0.0, min(1.0, (mx - 168) / 410.0)), 2)
                        self.settings["sfx_vol"] = val
                        self.settings["sfx"] = val > 0.0
                        self.assets.sfx_volume = val
                        if self.settings["sfx"]:
                            self.assets.play_sfx("punch", enabled=True)

                if self.state == "STAGE_SELECT":
                    for b in self.stage_buttons + [self.stage_back_btn]:
                        act = b.handle_event(event, mouse_pos)
                        if act:
                            self._handle_action(act)
                else:
                    btn_key = "OUTCOME" if self.state in ("VICTORY", "DEFEAT") else self.state
                    for b in self.buttons.get(btn_key, []):
                        act = b.handle_event(event, mouse_pos)
                        if act:
                            self._handle_action(act)

            self.arena.update(dt)
            if self.stage_notice_timer > 0:
                self.stage_notice_timer -= dt
                if self.stage_notice_timer <= 0:
                    self.stage_notice = ""

            if self.state == "CUTSCENE" and scenes:
                self.cutscene_timer += dt
                full_len = len(scenes[self.cutscene_idx]["text"])
                self.cutscene_char_pos = min(float(full_len), self.cutscene_char_pos + 38.0 * dt)
            elif self.state == "ENDING_CUTSCENE" and ENDING_CUTSCENE:
                self.cutscene_timer += dt
                full_len = len(ENDING_CUTSCENE[self.cutscene_idx]["text"])
                self.cutscene_char_pos = min(float(full_len), self.cutscene_char_pos + 38.0 * dt)

            elif self.state == "VERSUS":
                self.versus_timer -= dt
                if self.versus_timer <= 0:
                    self._start_match()

            elif self.state == "GAMEPLAY":
                self.pose_ctrl.update()
                self.effects.update(dt)
                if self.round_end_timer > 0:
                    self.round_end_timer -= dt
                    self.p1.update(dt, 0, False, self.effects)
                    self.p2.update(dt, 0, False, self.effects)
                    if self.round_end_timer <= 0:
                        self._finish_round_over()
                    # Vẫn vẽ frame K.O. & ăn mừng
                

                if self.effects.hit_stop <= 0 and self.round_end_timer <= 0:
                    if self.banner_timer > 0:
                        self.banner_timer -= dt
                        if self.banner_timer <= 0:
                            self.banner_text = ""
                    else:
                        if self.is_training:
                            self.p1.energy = min(100.0, self.p1.energy + 45.0 * dt)
                            if self.dummy_heal_timer > 0:
                                self.dummy_heal_timer -= dt
                            elif self.p2.hp < self.p2.max_hp:
                                self.p2.hp = min(self.p2.max_hp, self.p2.hp + int(220 * dt) + 1)
                        else:
                            self.match_stats["time"] += dt
                            self.timer = max(0.0, self.timer - dt)
                            if self.timer <= 0:
                                self._on_round_over(p1_won=(self.p1.hp >= self.p2.hp))

                        if self.combo_timer > 0:
                            self.combo_timer -= dt
                            if self.combo_timer <= 0:
                                self.combo = 0

                        keys = pygame.key.get_pressed()
                        self.p1.facing = 1 if self.p2.x >= self.p1.x else -1

                        p1_dir = self.pose_ctrl.move_dir if self.pose_ctrl.enabled else 0
                        if p1_dir == 0:
                            p1_dir = (-1 if keys[pygame.K_a] else 0) + (1 if keys[pygame.K_d] else 0)
                        p1_block = keys[pygame.K_s] or (self.pose_ctrl.enabled and self.pose_ctrl.want_block)

                        if self.pose_ctrl.enabled:
                            if self.pose_ctrl.want_jump:
                                self.p1.jump(self.effects)
                            if self.pose_ctrl.trigger_punch:
                                self.p1.trigger_attack("punch", self.assets, self.effects, self.settings["sfx"])
                            if self.pose_ctrl.trigger_kick:
                                self.p1.trigger_attack("kick", self.assets, self.effects, self.settings["sfx"])
                            if self.pose_ctrl.trigger_hidden:
                                self.p1.trigger_attack("hidden", self.assets, self.effects, self.settings["sfx"])
                            if self.pose_ctrl.trigger_special:
                                self.p1.trigger_attack("special", self.assets, self.effects, self.settings["sfx"])

                        self.p1.update(dt, p1_dir, p1_block, self.effects)
                        if self.is_training:
                            self.p2.update(dt, 0, False, self.effects)
                        else:
                            self.ai_ctrl.update(dt, self.p2, self.p1, self.assets, self.effects, self.settings["sfx"])
                            self.p2.update(dt, self.ai_ctrl.move_dir, self.ai_ctrl.want_block, self.effects)

                        if abs(self.p1.x - self.p2.x) < 62:
                            push = (62 - abs(self.p1.x - self.p2.x)) * 0.5
                            if self.p1.x <= self.p2.x:
                                self.p1.x -= push
                                if not self.p2.is_dummy:
                                    self.p2.x += push
                            else:
                                self.p1.x += push
                                if not self.p2.is_dummy:
                                    self.p2.x -= push

                        self._resolve_combat(self.p1, self.p2)
                        if not self.is_training:
                            self._resolve_combat(self.p2, self.p1)

            if self.state == "MAIN_MENU":
                ui.draw_main_menu(self.screen, self.assets, self.arena, self.buttons["MAIN_MENU"], self.pose_ctrl.status_text, self._get_save_label())
            elif self.state == "STAGE_SELECT":
                ui.draw_stage_select(self.screen, self.assets, self.arena, STAGES, self.max_unlocked, self.stage_buttons, self.stage_back_btn, self.stage_notice)
            elif self.state == "CUTSCENE" and scenes:
                sc = scenes[self.cutscene_idx]
                typed = sc["text"][:int(self.cutscene_char_pos)]
                ui.draw_cutscene(self.screen, self.assets, self.arena, sc, typed, self.cutscene_idx, len(scenes), self.cutscene_timer, f"Màn {self.stage_idx + 1}/5")
            elif self.state == "ENDING_CUTSCENE" and ENDING_CUTSCENE:
                sc = ENDING_CUTSCENE[self.cutscene_idx]
                typed = sc["text"][:int(self.cutscene_char_pos)]
                ui.draw_cutscene(self.screen, self.assets, self.arena, sc, typed, self.cutscene_idx, len(ENDING_CUTSCENE), self.cutscene_timer, "Hồi Kết")
            elif self.state == "VERSUS":
                ui.draw_versus_screen(self.screen, self.assets, self.arena, PLAYER_CONFIG, st_cfg, self.versus_timer)
            elif self.state in ("GAMEPLAY", "PAUSE", "VICTORY", "DEFEAT"):
                ox, oy = self.effects.get_offset()
                center_x = (self.p1.x + self.p2.x) * 0.5
                self.arena.draw(self.screen, center_x, ox, oy)
                self.p1.draw(self.screen, ox, oy, assets=self.assets)
                self.p2.draw(self.screen, ox, oy, assets=self.assets)
                self.effects.draw(self.screen, self.assets.fonts["h2"])
                ui.draw_gameplay_hud(
                    self.screen, self.assets, self.p1, self.p2,
                    self.timer, self.round_num, self.p1_wins, self.p2_wins,
                    self.combo, self.pose_ctrl, self.banner_text,
                    self.stage_idx + 1, is_training=self.is_training
                )
                if self.state == "PAUSE":
                    ui.draw_pause_menu(self.screen, self.assets, self.buttons["PAUSE"])
                elif self.state in ("VICTORY", "DEFEAT"):
                    is_final = (self.stage_idx == len(STAGES) - 1)
                    ui.draw_outcome_screen(self.screen, self.assets, self.state == "VICTORY", is_final, self.buttons["OUTCOME"])
            elif self.state == "TUTORIAL":
                ui.draw_tutorial(self.screen, self.assets, self.buttons["TUTORIAL"])
            elif self.state == "RESULTS":
                ui.draw_results_screen(self.screen, self.assets, self.match_stats, self.last_match_won, self.buttons["RESULTS"])
            elif self.state == "SETTINGS":
                ui.draw_settings_screen(self.screen, self.assets, self.buttons["SETTINGS"], self.settings, self.pose_ctrl.status_text)

            pygame.display.flip()


if __name__ == "__main__":
    GameApp().run()
