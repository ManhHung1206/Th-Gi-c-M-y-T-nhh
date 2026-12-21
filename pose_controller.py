import os
import time
import ssl
import urllib.request
import pygame

try:
    import cv2
except ImportError:
    cv2 = None

try:
    import mediapipe as mp
except ImportError:
    mp = None

try:
    from ultralytics import YOLO
except ImportError:
    YOLO = None

HAND_MODEL_URL = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"


class PoseController:
    """
    Kết hợp YOLO + MediaPipe Hands:
    - Tay trái (nửa trái khung hình):
      + Chỉ 1 ngón trỏ sang trái / phải: Lùi / Tiến
      + Xòe 5 ngón: Nhảy
      + Nắm tay (0 ngón): Đỡ đòn
    - Tay phải (nửa phải khung hình):
      + 1 ngón: Đấm | 2 ngón: Đá | 3 ngón: Kỹ năng ẩn | 5 ngón: Tuyệt chiêu
    """

    def __init__(self):
        self.enabled = False
        self.auto_keep_on = True
        self.cap = None
        self._last_ts_ms = 0
        self._fail_frames = 0
        self._last_retry = 0.0
        self.hands = None
        self.landmarker = None
        self.yolo_model = None
        self.use_tasks = False
        self.status_text = "Camera AI: Đang chờ"
        self.last_preview = None
        self.current_action = "Sẵn sàng"

        self.move_dir = 0
        self.want_block = False
        self.want_jump = False
        self.trigger_punch = False
        self.trigger_kick = False
        self.trigger_special = False
        self.trigger_hidden = False

        self._cd_punch = 0.0
        self._cd_kick = 0.0
        self._cd_special = 0.0
        self._cd_hidden = 0.0
        self._frame_idx = 0
        self._last_yolo_box = None
        self._last_time = time.time()

    def _find_or_download_model(self):
        candidates = [
            "hand_landmarker.task",
            os.path.join(os.getcwd(), "hand_landmarker.task"),
            os.path.join(os.path.dirname(os.path.abspath(__file__)), "hand_landmarker.task"),
            os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "hand_landmarker.task"),
        ]
        for p in candidates:
            if os.path.exists(p) and os.path.getsize(p) > 100000:
                return p
        target = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hand_landmarker.task")
        try:
            urllib.request.urlretrieve(HAND_MODEL_URL, target)
            if os.path.exists(target) and os.path.getsize(target) > 100000:
                return target
        except Exception as e:
            print("Standard download failed, retrying without SSL verify:", e)
        try:
            ctx = ssl._create_unverified_context()
            with urllib.request.urlopen(HAND_MODEL_URL, context=ctx, timeout=20) as resp, open(target, "wb") as out:
                out.write(resp.read())
            if os.path.exists(target) and os.path.getsize(target) > 100000:
                return target
        except Exception as e2:
            print("Failed to download hand_landmarker.task:", e2)
        return None

    def _open_camera(self):
        backends = []
        if hasattr(cv2, "CAP_DSHOW"):
            backends.append(cv2.CAP_DSHOW)
        if hasattr(cv2, "CAP_MSMF"):
            backends.append(cv2.CAP_MSMF)
        backends.append(None)

        for idx in (0, 1, 2):
            for be in backends:
                cap = None
                try:
                    cap = cv2.VideoCapture(idx, be) if be is not None else cv2.VideoCapture(idx)
                    if cap and cap.isOpened():
                        ok, _ = cap.read()
                        if ok:
                            return cap
                    if cap:
                        cap.release()
                except Exception:
                    if cap:
                        try:
                            cap.release()
                        except Exception:
                            pass
        return None

    def start(self):
        self.auto_keep_on = True
        if cv2 is None:
            self.status_text = "Thiếu OpenCV - Dùng phím phụ"
            self.enabled = False
            return False

        try:
            self.cap = self._open_camera()
            if not self.cap or not self.cap.isOpened():
                self.status_text = "Đang tìm Webcam..."
                self.enabled = False
                return False

            self._fail_frames = 0
            if YOLO is not None and self.yolo_model is None:
                try:
                    self.yolo_model = YOLO("yolov8n.pt")
                except Exception:
                    self.yolo_model = None

            ai_ok = False
            if mp is not None:
                if hasattr(mp, "solutions") and hasattr(mp.solutions, "hands"):
                    try:
                        self.hands = mp.solutions.hands.Hands(
                            max_num_hands=2,
                            min_detection_confidence=0.45,
                            min_tracking_confidence=0.45,
                        )
                        self.use_tasks = False
                        ai_ok = True
                    except Exception as e:
                        print("MediaPipe Solutions init error:", e)
                if not ai_ok and hasattr(mp, "tasks"):
                    try:
                        from mediapipe.tasks import python as mp_python
                        from mediapipe.tasks.python import vision as mp_vision
                        model_path = self._find_or_download_model()
                        if model_path:
                            with open(model_path, "rb") as f:
                                model_buf = f.read()
                            base_opts = mp_python.BaseOptions(model_asset_buffer=model_buf)
                            opts = mp_vision.HandLandmarkerOptions(
                                base_options=base_opts,
                                running_mode=mp_vision.RunningMode.VIDEO,
                                num_hands=2,
                                min_hand_detection_confidence=0.45,
                                min_tracking_confidence=0.45,
                            )
                            self.landmarker = mp_vision.HandLandmarker.create_from_options(opts)
                            self.use_tasks = True
                            ai_ok = True
                    except Exception as e:
                        print("MediaPipe Tasks init error:", e)

            self.enabled = True
            if ai_ok:
                mode_lbl = "YOLO + MediaPipe" if self.yolo_model else "MediaPipe Hands"
                self.status_text = f"Camera AI: Bật ({mode_lbl})"
            else:
                self.status_text = "Camera: Bật (Webcam)"
            return True
        except Exception as e:
            print("Camera start error:", e)
            self.status_text = "Lỗi mở Camera - Đang thử lại..."
            self.enabled = False
            return False

    def stop(self):
        self.enabled = False
        if self.cap is not None:
            try:
                self.cap.release()
            except Exception:
                pass
            self.cap = None
        if self.landmarker is not None:
            try:
                self.landmarker.close()
            except Exception:
                pass
            self.landmarker = None
        self.hands = None
        self.last_preview = None
        self.move_dir = 0
        self.want_block = False
        self.want_jump = False

    def _count_fingers(self, lm):
        # Kiểm tra từng ngón có duỗi thẳng không (so khoảng cách tới cổ tay 0)
        wrist = lm[0]
        def dist(a, b):
            return ((a.x - b.x) ** 2 + (a.y - b.y) ** 2) ** 0.5

        up = 0
        for tip, pip in [(8, 6), (12, 10), (16, 14), (20, 18)]:
            if dist(lm[tip], wrist) > dist(lm[pip], wrist) * 1.12:
                up += 1
        if abs(lm[4].x - lm[2].x) > 0.055:
            up += 1
        return up

    def _is_index_only(self, lm):
        # Kiểm tra chỉ có ngón trỏ (8) duỗi, 3 ngón (12, 16, 20) gập lại
        wrist = lm[0]
        def dist(a, b):
            return ((a.x - b.x) ** 2 + (a.y - b.y) ** 2) ** 0.5

        idx_open = dist(lm[8], wrist) > dist(lm[6], wrist) * 1.15
        mid_closed = dist(lm[12], wrist) < dist(lm[10], wrist) * 1.10
        ring_closed = dist(lm[16], wrist) < dist(lm[14], wrist) * 1.10
        pinky_closed = dist(lm[20], wrist) < dist(lm[18], wrist) * 1.10
        return idx_open and mid_closed and ring_closed and pinky_closed

    def _detect_yolo_person(self, frame):
        if self.yolo_model is None:
            return None
        if self._frame_idx % 4 != 0 and self._last_yolo_box is not None:
            return self._last_yolo_box
        try:
            results = self.yolo_model.predict(frame, classes=[0], imgsz=320, conf=0.45, verbose=False)
            best_box = None
            best_area = 0
            for r in results:
                for b in r.boxes:
                    x1, y1, x2, y2 = map(int, b.xyxy[0].tolist())
                    area = (x2 - x1) * (y2 - y1)
                    if area > best_area:
                        best_area = area
                        best_box = (x1, y1, x2, y2)
            self._last_yolo_box = best_box
            return best_box
        except Exception:
            return None

    def update(self):
        now = time.time()
        dt = min(0.1, now - self._last_time)
        self._last_time = now
        self._cd_punch = max(0.0, self._cd_punch - dt)
        self._cd_kick = max(0.0, self._cd_kick - dt)
        self._cd_special = max(0.0, self._cd_special - dt)
        self._cd_hidden = max(0.0, self._cd_hidden - dt)

        self.trigger_punch = False
        self.trigger_kick = False
        self.trigger_special = False
        self.trigger_hidden = False
        self.move_dir = 0
        self.want_block = False
        self.want_jump = False

        if not self.enabled or self.cap is None:
            if self.auto_keep_on and (now - self._last_retry >= 2.0):
                self._last_retry = now
                self.start()
            return

        ok, frame = self.cap.read()
        if not ok:
            self._fail_frames += 1
            if self._fail_frames >= 20 and self.auto_keep_on:
                self.stop()
                self._last_retry = now
                self.start()
            return
        self._fail_frames = 0

        self._frame_idx += 1
        frame = cv2.flip(frame, 1)
        h, w, _ = frame.shape

        yolo_box = self._detect_yolo_person(frame)
        if yolo_box is not None:
            x1, y1, x2, y2 = yolo_box
            cv2.rectangle(frame, (x1, y1), (x2, y2), (16, 185, 129), 2)

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        hands_list = []
        if self.use_tasks and self.landmarker is not None:
            try:
                ts_ms = max(self._last_ts_ms + 1, int(time.time() * 1000))
                self._last_ts_ms = ts_ms
                mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
                res = self.landmarker.detect_for_video(mp_img, ts_ms)
                if res.hand_landmarks:
                    hands_list = res.hand_landmarks
            except Exception:
                pass
        elif self.hands is not None:
            try:
                res = self.hands.process(rgb)
                if res.multi_hand_landmarks:
                    hands_list = [hl.landmark for hl in res.multi_hand_landmarks]
            except Exception:
                pass

        cv2.line(frame, (w // 2, 0), (w // 2, h), (100, 116, 139), 1)
        actions_lbl = []

        for lm in hands_list:
            wrist_px, wrist_py = int(lm[0].x * w), int(lm[0].y * h)
            if yolo_box is not None:
                x1, y1, x2, y2 = yolo_box
                if not (x1 - 40 <= wrist_px <= x2 + 40 and y1 - 40 <= wrist_py <= y2 + 40):
                    continue

            connections = [
                (0,1),(1,2),(2,3),(3,4),
                (0,5),(5,6),(6,7),(7,8),
                (5,9),(9,10),(10,11),(11,12),
                (9,13),(13,14),(14,15),(15,16),
                (13,17),(17,18),(18,19),(19,20),(0,17)
            ]
            for a, b in connections:
                pa = (int(lm[a].x * w), int(lm[a].y * h))
                pb = (int(lm[b].x * w), int(lm[b].y * h))
                cv2.line(frame, pa, pb, (34, 211, 238), 2)
            for pt in lm:
                cv2.circle(frame, (int(pt.x * w), int(pt.y * h)), 4, (250, 204, 21), -1)

            wrist_x = lm[0].x
            fingers = self._count_fingers(lm)

            if wrist_x < 0.5:
                # TAY TRÁI: Chỉ hướng bằng 1 ngón trỏ (từ khớp 5 tới đầu ngón 8)
                if self._is_index_only(lm):
                    dx = lm[8].x - lm[5].x
                    p5 = (int(lm[5].x * w), int(lm[5].y * h))
                    p8 = (int(lm[8].x * w), int(lm[8].y * h))
                    cv2.arrowedLine(frame, p5, p8, (253, 224, 71), 3, tipLength=0.35)
                    if dx < -0.045:
                        self.move_dir = -1
                        actions_lbl.append("Lùi")
                    elif dx > 0.045:
                        self.move_dir = 1
                        actions_lbl.append("Tiến")
                elif fingers == 0:
                    self.want_block = True
                    actions_lbl.append("Đỡ")
                elif fingers >= 5:
                    self.want_jump = True
                    actions_lbl.append("Nhảy")
            else:
                # TAY PHẢI: Đánh đấm & kỹ năng
                if fingers == 1 and self._cd_punch <= 0:
                    self.trigger_punch = True
                    self._cd_punch = 0.35
                    actions_lbl.append("Đấm")
                elif fingers == 2 and self._cd_kick <= 0:
                    self.trigger_kick = True
                    self._cd_kick = 0.48
                    actions_lbl.append("Đá")
                elif fingers == 3 and self._cd_hidden <= 0:
                    self.trigger_hidden = True
                    self._cd_hidden = 0.85
                    actions_lbl.append("Skill ẩn")
                elif fingers >= 5 and self._cd_special <= 0:
                    self.trigger_special = True
                    self._cd_special = 0.85
                    actions_lbl.append("Tuyệt chiêu")

        if self.landmarker is None and self.hands is None:
            self.current_action = "Thiếu MediaPipe"
        else:
            self.current_action = " + ".join(actions_lbl) if actions_lbl else "Đứng yên"
        small = cv2.resize(frame, (176, 132))
        small_rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
        self.last_preview = pygame.image.frombuffer(small_rgb.tobytes(), (176, 132), "RGB")
