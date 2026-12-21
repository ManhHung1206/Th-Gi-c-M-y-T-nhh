import os

SCREEN_W = 960
SCREEN_H = 540
FPS = 60
GROUND_Y = 448
GRAVITY = 1950.0
ROUND_TIME = 99

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
SAVE_FILE = os.path.join(BASE_DIR, "save_data.json")

# Bảng màu
C_BG = (10, 12, 22)
C_PANEL = (16, 20, 34)
C_BORDER = (71, 85, 105)
C_WHITE = (248, 250, 252)
C_GOLD = (245, 158, 11)
C_YELLOW = (253, 224, 71)
C_CYAN = (34, 211, 238)
C_RED = (239, 68, 68)
C_GREEN = (52, 211, 153)
C_PURPLE = (168, 85, 247)
C_ORANGE = (249, 115, 22)
C_GRAY = (148, 163, 184)

# Nhân vật chính duy nhất của cốt truyện
PLAYER_CONFIG = {
    "id": "kaito",
    "name": "Kaito",
    "title": "Võ Sĩ Vô Danh",
    "hp": 135,
    "atk": 15,
    "speed": 310,
    "color": C_CYAN,
    "robe_color": (28, 52, 92),
    "scarf_color": (34, 211, 238),
    "hidden_skill": "Long Quyền Bộc Phá",
    "weapon": None,
}

# Hình nộm đấu tập đứng yên
DUMMY_CONFIG = {
    "id": "dummy",
    "name": "Hình Nộm Tập Luyện",
    "title": "Mục Tiêu Đứng Yên",
    "arena": "Sân Tập Võ Đường",
    "theme": "bamboo_dawn",
    "bg": "bg_c1_4.png",
    "hp": 500,
    "atk": 0,
    "speed": 0,
    "color": C_GOLD,
    "robe_color": (138, 92, 52),
    "scarf_color": (239, 68, 68),
    "hidden_skill": "Không có",
    "weapon": None,
    "is_dummy": True,
}

# Cốt truyện 5 Màn thi đấu từ Dễ đến Cực khó
STAGES = [
    {
        "id": "c1_1",
        "stage_num": 1,
        "name": "Lâm Phong",
        "title": "Môn Đệ Làng Trúc",
        "arena": "Sân Đình Làng Trúc",
        "theme": "bamboo_dawn",
        "bg": "bg_c1_1.png",
        "hp": 100,
        "atk": 9,
        "speed": 225,
        "aggro": 0.34,
        "block": 0.12,
        "color": C_GREEN,
        "robe_color": (34, 88, 62),
        "scarf_color": (110, 231, 183),
        "hidden_skill": "Thanh Phong Cước",
        "weapon": None,
        "diff": "Dễ",
        "cutscene": [
            {
                "bg": "story_master.png",
                "fx": "leaves",
                "speaker": "Sư phụ Huyền Vũ",
                "color": C_GOLD,
                "portrait": "kaito",
                "text": "Kaito, Huyết Nguyệt đã mọc. Tà khí của Kurogane đang lan khắp võ lâm — hãy mang theo khăn xanh và Long Quyền xuống núi!",
            },
            {
                "bg": "story_master.png",
                "fx": "leaves",
                "speaker": "Kaito",
                "color": C_CYAN,
                "portrait": "kaito",
                "text": "Đệ tử xin khắc ghi lời thầy! Con sẽ đánh thức các cao thủ bị mê hoặc và phá tan phong ấn Huyết Nguyệt!",
            },
            {
                "bg": "story_eclipse.png",
                "fx": "embers",
                "speaker": "Lâm Phong",
                "color": C_GREEN,
                "portrait": "c1_1",
                "text": "Sư đệ Kaito! Trước khi lên đường, hãy cho sư huynh xem bản lĩnh của đệ tại Sân Đình Làng Trúc này!",
            },
        ],
    },
    {
        "id": "c1_3",
        "stage_num": 2,
        "name": "Hắc Hổ",
        "title": "Mãnh Thú Cổ Trấn",
        "arena": "Cầu Đá Hoa Anh Đào",
        "theme": "sakura_sunset",
        "bg": "bg_c1_2.png",
        "hp": 125,
        "atk": 12,
        "speed": 245,
        "aggro": 0.46,
        "block": 0.20,
        "color": C_ORANGE,
        "robe_color": (124, 45, 18),
        "scarf_color": (251, 146, 60),
        "hidden_skill": "Mãnh Hổ Phá",
        "weapon": None,
        "diff": "Trung bình",
        "cutscene": [
            {
                "bg": "story_eclipse.png",
                "fx": "embers",
                "speaker": "Người dẫn chuyện",
                "color": C_GOLD,
                "portrait": "kaito",
                "text": "Vượt qua Làng Trúc, Kaito đặt chân tới Cầu Đá Hoa Anh Đào — nơi tà khí Huyết Nguyệt đang bùng phát dữ dội.",
            },
            {
                "bg": "bg_c1_2.png",
                "fx": "sakura",
                "speaker": "Hắc Hổ",
                "color": C_ORANGE,
                "portrait": "c1_3",
                "text": "Grrr... Mùi Long Quyền của lão già Huyền Vũ! Kẻ nào dám bước qua cầu, ta sẽ xé nát kẻ đó!",
            },
        ],
    },
    {
        "id": "c2_4",
        "stage_num": 3,
        "name": "Akira",
        "title": "Kiếm Khách Vô Ảnh",
        "arena": "Võ Đường Đêm Mưa",
        "theme": "rain_dojo",
        "bg": "bg_c1_3.png",
        "hp": 150,
        "atk": 14,
        "speed": 270,
        "aggro": 0.60,
        "block": 0.28,
        "color": C_RED,
        "robe_color": (69, 26, 48),
        "scarf_color": (244, 63, 94),
        "hidden_skill": "Tật Phong Trảm",
        "weapon": "katana",
        "diff": "Khá khó",
        "cutscene": [
            {
                "bg": "bg_c1_3.png",
                "fx": "rain",
                "speaker": "Akira",
                "color": C_RED,
                "portrait": "c2_4",
                "text": "Ta không bị Hắc Ám điều khiển, Kaito. Ta chỉ muốn thử xem lưỡi Katana này có chém đứt được Long Quyền của ngươi không!",
            },
            {
                "bg": "bg_c1_3.png",
                "fx": "rain",
                "speaker": "Kaito",
                "color": C_CYAN,
                "portrait": "kaito",
                "text": "Kiếm ý thật sắc bén! Nếu ngươi muốn phân tài cao thấp dưới cơn mưa này, ta sẵn sàng tiếp chiêu!",
            },
        ],
    },
    {
        "id": "c3_3",
        "stage_num": 4,
        "name": "Băng Long",
        "title": "Hộ Pháp Tuyết Sơn",
        "arena": "Đỉnh Núi Tuyết Trắng",
        "theme": "snow_peak",
        "bg": "bg_c3_3.png",
        "hp": 180,
        "atk": 16,
        "speed": 285,
        "aggro": 0.72,
        "block": 0.36,
        "color": C_CYAN,
        "robe_color": (22, 78, 99),
        "scarf_color": (165, 243, 252),
        "hidden_skill": "Hàn Băng Chưởng",
        "weapon": None,
        "diff": "Khó",
        "cutscene": [
            {
                "bg": "bg_c3_3.png",
                "fx": "snow",
                "speaker": "Băng Long",
                "color": C_CYAN,
                "portrait": "c3_3",
                "text": "Phía sau ta là Ngai Vàng Huyết Nguyệt. Nếu ngay cả cái lạnh Tuyết Sơn ngươi còn không chịu nổi, đừng hòng gặp Kurogane!",
            },
            {
                "bg": "bg_c3_3.png",
                "fx": "snow",
                "speaker": "Kaito",
                "color": C_GOLD,
                "portrait": "kaito",
                "text": "Ngọn lửa võ đạo trong ta không bao giờ tắt trước băng giá. Xin tiền bối hãy mở đường!",
            },
        ],
    },
    {
        "id": "c3_4",
        "stage_num": 5,
        "name": "Kurogane",
        "title": "Chúa Tể Đấu Trường",
        "arena": "Ngai Vàng Huyết Nguyệt",
        "theme": "blood_moon",
        "bg": "bg_c3_4.png",
        "hp": 235,
        "atk": 19,
        "speed": 300,
        "aggro": 0.85,
        "block": 0.44,
        "color": C_PURPLE,
        "robe_color": (46, 16, 68),
        "scarf_color": (192, 132, 252),
        "hidden_skill": "Hắc Ám Thôn Phệ",
        "weapon": "greatsword",
        "diff": "Cực khó (Trùm Cuối)",
        "cutscene": [
            {
                "bg": "story_eclipse.png",
                "fx": "embers",
                "speaker": "Chúa Tể Kurogane",
                "color": C_PURPLE,
                "portrait": "c3_4",
                "text": "Ngươi đã vượt qua 4 ải để tới đây. Sư phụ ngươi năm xưa cũng từng đứng tại Ngai Vàng này... và thất bại!",
            },
            {
                "bg": "bg_c3_4.png",
                "fx": "embers",
                "speaker": "Kaito",
                "color": C_GOLD,
                "portrait": "kaito",
                "text": "Lần này sẽ khác, Kurogane! Ta sẽ giải trừ phong ấn và kết thúc kỷ nguyên Huyết Nguyệt ngay tại đây!",
            },
        ],
    },
]


ENDING_CUTSCENE = [
    {
        "bg": "story_ending.png",
        "fx": "sakura",
        "speaker": "Người dẫn chuyện",
        "color": C_GOLD,
        "portrait": "kaito",
        "text": "Kurogane gục ngã, màn sương Hắc Ám tan biến. Ánh bình minh rực rỡ xua tan Huyết Nguyệt trên đỉnh núi thiêng.",
    },
    {
        "bg": "story_ending.png",
        "fx": "sakura",
        "speaker": "Sư phụ Huyền Vũ",
        "color": C_CYAN,
        "portrait": "kaito",
        "text": "Con đã làm được rồi, Kaito! Võ đạo chân chính nằm ở trái tim kiên định. Chúc mừng tân Vua Đấu Trường!",
    },
]

ALL_BACKGROUNDS = [
    "bg_c1_1.png", "bg_c1_2.png", "bg_c1_3.png", "bg_c1_4.png",
    "bg_c2_1.png", "bg_c2_2.png", "bg_c2_3.png", "bg_c2_4.png",
    "bg_c3_1.png", "bg_c3_2.png", "bg_c3_3.png", "bg_c3_4.png",
    "bg_city.png", "bg_ancient.png", "bg_factory.png", "bg_throne.png",
]


# Câu thoại biểu cảm (Khịa / Tức giận / Tung Skill) riêng cho từng nhân vật
CHARACTER_QUOTES = {
    "kaito": {
        "cutin": ["TA TỨC GIẬN RỒI ĐẤY!!", "KKK, TA TỚI ĐÂY!!", "ĐỪNG CÓ COI THƯỜNG TA!!"],
        "taunt": ["Kkk, ta tới đây!", "Đánh thế mà đòi thắng ta à?", "Khởi động xong chưa đấy?"],
        "rage": ["Đủ rồi! Ta tức giận thật sự rồi đấy!!", "Đừng có ép ta phải tung hết sức!!"],
        "skill": ["Long Quyền Bộc Phá!! Đỡ lấy này!!", "Cảm nhận sức mạnh Rồng Xanh đi!!"],
    },
    "c1_1": {
        "cutin": ["CHẬM QUÁ ĐẤY BẠN ƠI!!", "ĐỪNG HÒNG CHẠY THOÁT!!", "GIÓ NỔI LÊN RỒI ĐẤY!!"],
        "taunt": ["Kkk, chậm như rùa thế bạn ơi!", "Gió thổi còn nhanh hơn nắm đấm của ngươi!", "Đứng yên cho ta đá phát nào!"],
        "rage": ["Hừ, ngươi làm ta nổi giận rồi đấy!!", "Đừng hòng chạy thoát khỏi cơn gió này!!"],
        "skill": ["Thanh Phong Cước!! Cuốn bay tất cả!!", "Lốc xoáy Làng Trúc! Tiếp chiêu đi!!"],
    },
    "c1_3": {
        "cutin": ["TA ĐIÊN TIẾT RỒI ĐẤY!!", "NGON THÌ NHÀO VÔ!!", "CHUẨN BỊ ĂN VUỐT ĐI!!"],
        "taunt": ["Grrr... Kkk, ngon thì nhào vô!!", "Đấm như gãi ngứa cho hổ vậy!", "Chuẩn bị ăn vuốt đi nhóc!"],
        "rage": ["RỐNG!! Ta điên tiết lên rồi đấy!!", "Xé xác ngươi ra làm trăm mảnh!!"],
        "skill": ["Mãnh Hổ Phá!! Nuốt chửng ngươi!!", "Móng vuốt rực lửa!! Chết đi!!"],
    },
    "c2_4": {
        "cutin": ["CHẾT DƯỚI LƯỠI KIẾM ĐI!!", "HMPH, QUÁ CHẬM!!", "MỘT NHÁT KẾT LIỄU!!"],
        "taunt": ["Hmph, quá chậm.", "Kiếm của ngươi không chạm nổi vạt áo ta đâu.", "Kkk, định múa rìu qua mắt thợ à?"],
        "rage": ["Ngươi dám làm rách áo ta?! Tới số rồi!!", "Đủ trò rồi đấy... Chết dưới lưỡi kiếm đi!"],
        "skill": ["Tật Phong Trảm!! Chém đứt không gian!!", "Nhìn cho kỹ... Một nhát kết liễu!!"],
    },
    "c3_3": {
        "cutin": ["ĐÓNG BĂNG VĨNH VIỄN ĐI!!", "RUN CẦM CẬP RỒI KÌA!!", "NẾM MÙI GIÁ BUỐT ĐI!!"],
        "taunt": ["Nhiệt huyết của ngươi chỉ đến thế thôi sao?", "Kkk, run cầm cập rồi kìa!", "Tuyết Sơn không dành cho kẻ yếu!"],
        "rage": ["Ngươi đã đánh thức cơn bão tuyết rồi!!", "Ta tức giận rồi đấy! Đóng băng đi!!"],
        "skill": ["Hàn Băng Chưởng!! Đóng băng toàn bộ!!", "Nếm mùi giá buốt ngàn năm đi!!"],
    },
    "c3_4": {
        "cutin": ["QUỲ XUỐNG TRƯỚC TA!!", "CHÚA TỂ NỔI GIẬN RỒI!!", "BÓNG TỐI NUỐT CHỬNG!!"],
        "taunt": ["Kkk... Kiến hôi dám khiêu chiến Chúa Tể?!", "Quá yếu ớt! Quỳ xuống đi!", "Ta chấp ngươi đánh trước đấy!"],
        "rage": ["LÁO XƯỢC!! Ta sẽ nghiền nát ngươi!!", "Ngươi khiến Chúa Tể nổi giận... Kết thúc rồi!!"],
        "skill": ["Hắc Ám Thôn Phệ!! Nuốt chửng tất cả!!", "Tuyệt vọng đi!! Bóng tối vô tận!!"],
    },
}
