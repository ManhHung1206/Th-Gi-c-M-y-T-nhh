# VUA ĐẤU TRƯỜNG — TÓM TẮT CỐT TRUYỆN & HƯỚNG DẪN CHƠI

## 1. Giới thiệu tổng quan
**Vua Đấu Trường** là tựa game đối kháng 2D viết bằng **Python + Pygame**, tích hợp **MediaPipe & YOLO** để nhận diện cử chỉ hai bàn tay qua webcam theo thời gian thực (có hỗ trợ chơi bằng bàn phím).

- **Nhân vật chính:** **Kaito** — *Võ Sĩ Vô Danh* (`HP: 135`, `Công: 15`, Kỹ năng ẩn: *Long Quyền Bộc Phá*).
- **Chế độ chơi:**
  - **Chơi mới / Tiếp tục:** Theo cốt truyện 5 màn (lưu tiến trình tự động vào `save_data.json`).
  - **Đấu tập:** Đánh với Hình Nộm Tập Luyện (nộ hồi nhanh để tập tung skill; bấm `R` hồi máu hình nộm, `B` đổi nền sân đấu).
  - **Cài đặt:** Bật/tắt & chỉnh âm lượng Nhạc nền (BGM), Âm thanh hiệu ứng (SFX), bật/tắt Camera AI.

---

## 2. Tóm tắt cốt truyện 5 màn
Khi **Huyết Nguyệt** xuất hiện, tà khí của **Chúa Tể Kurogane** lan khắp võ lâm, làm mất cân bằng giới võ đạo. **Sư phụ Huyền Vũ** trao chiếc khăn xanh cùng tuyệt kỹ **Long Quyền** cho đệ tử **Kaito**, giao phó sứ mệnh xuống núi đánh thức các cao thủ và phá tan phong ấn Huyết Nguyệt:

| Màn | Đối thủ | Danh hiệu | Đấu trường | Kỹ năng ẩn | Độ khó |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **1** | **Lâm Phong** | Môn Đệ Làng Trúc | Sân Đình Làng Trúc | Thanh Phong Cước | Dễ |
| **2** | **Hắc Hổ** | Mãnh Thú Cổ Trấn | Cầu Đá Hoa Anh Đào | Mãnh Hổ Phá | Trung bình |
| **3** | **Akira** | Kiếm Khách Vô Ảnh | Võ Đường Đêm Mưa | Tật Phong Trảm | Khá khó |
| **4** | **Băng Long** | Hộ Pháp Tuyết Sơn | Đỉnh Núi Tuyết Trắng | Hàn Băng Chưởng | Khó |
| **5** | **Kurogane** | Chúa Tể Đấu Trường | Ngai Vàng Huyết Nguyệt | Hắc Ám Thôn Phệ | Cực khó (Trùm Cuối) |

- **Diễn biến chính:**
  - **Màn 1:** Kaito từ biệt Sư phụ Huyền Vũ, vượt qua thử thách chia tay của sư huynh Lâm Phong tại Sân Đình Làng Trúc.
  - **Màn 2:** Tới Cầu Đá Hoa Anh Đào, Kaito đối đầu Hắc Hổ đang bị tà khí Huyết Nguyệt kích động.
  - **Màn 3:** Tại Võ Đường Đêm Mưa, kiếm khách Akira chủ động giao đấu để kiểm chứng xem Katana có chém đứt được Long Quyền hay không.
  - **Màn 4:** Lên Đỉnh Núi Tuyết Trắng, Kaito vượt qua thử thách băng giá của Hộ Pháp Băng Long để mở đường lên Ngai Vàng.
  - **Màn 5 (Trùm cuối):** Đối mặt Kurogane tại Ngai Vàng Huyết Nguyệt. Khi máu Boss xuống dưới 50%, Kurogane bước vào trạng thái **Cuồng Nộ** (tăng 25% sức tấn công).
- **Kết thúc:** Đánh bại Kurogane, màn sương Hắc Ám tan biến, bình minh trở lại và Sư phụ Huyền Vũ công nhận Kaito là **Tân Vua Đấu Trường**.

---

## 3. Cách chơi & Điều khiển

### A. Điều khiển bằng Camera AI (2 bàn tay qua Webcam)
| Bàn tay | Cử chỉ | Hành động |
| :--- | :--- | :--- |
| **Tay Trái** *(nửa trái khung hình)* | Chỉ 1 ngón trỏ trái / phải | Lùi / Tiến |
| **Tay Trái** *(nửa trái khung hình)* | Xòe cả 5 ngón tay | Nhảy |
| **Tay Trái** *(nửa trái khung hình)* | Nắm chặt bàn tay (0 ngón) | Đỡ đòn |
| **Tay Phải** *(nửa phải khung hình)* | Giơ 1 ngón | Đấm |
| **Tay Phải** *(nửa phải khung hình)* | Giơ 2 ngón | Đá |
| **Tay Phải** *(nửa phải khung hình)* | Giơ 3 ngón | Kỹ năng ẩn *(tốn 60% Nộ)* |
| **Tay Phải** *(nửa phải khung hình)* | Giơ 5 ngón | Tuyệt chiêu cuối *(tốn 100% Nộ)* |

### B. Điều khiển bằng Bàn phím
- `A` / `D`: Lùi / Tiến
- `W`: Nhảy
- `S`: Đỡ đòn *(giảm sát thương đòn thường; không đỡ được Kỹ năng ẩn & Tuyệt chiêu)*
- `J`: Đấm
- `K`: Đá *(sát thương 1.3x)*
- `H`: Kỹ năng ẩn *(cần ≥ 60% Nộ, sát thương 2.1x)*
- `L`: Tuyệt chiêu cuối *(cần 100% Nộ, sát thương 2.3x + hiệu ứng Cut-in điện ảnh)*
- `SPACE`: Tua nhanh / qua câu thoại Cutscene, hoặc vào trận ngay ở màn hình VS
- `ENTER`: Bỏ qua toàn bộ Cutscene
- `F11`: Bật / tắt chế độ Toàn màn hình (Fullscreen)
- `ESC`: Tạm dừng trận đấu
- `Q`: Thoát game

---

## 4. Thể lệ trận đấu & Xếp hạng
- Mỗi màn đấu theo thể thức **BO3 (Thắng 2/3 hiệp)**, mỗi hiệp tối đa **99 giây**.
- Đánh trúng đối thủ hoặc đỡ đòn giúp tích **Thanh Nộ (Energy)** để tung **Kỹ năng ẩn (60%)** và **Tuyệt chiêu (100%)**.
- Kết thúc màn đấu, hệ thống tổng kết **Thời gian**, **Chuỗi liên hoàn tối đa (Combo)**, **Tổng sát thương** và **Xếp hạng**.

---

## 5. Yêu cầu cài đặt & Chạy game
- **Python:** 3.10 – 3.12 (khuyến nghị 3.12)
- **Thư viện cần thiết (`requirements.txt`):**
  ```bash
  pip install pygame pillow numpy opencv-python mediapipe ultralytics
  ```
- **Chạy game:**
  ```bash
  python main.py
  ```
- **Lưu ý khi quay video / demo:**
  - Đặt webcam ngang tầm ngực/vai, đủ ánh sáng và tránh nền quá rối để tay trái/tay phải nhận diện mượt.
  - Nếu máy không có webcam hoặc muốn demo nhanh, vào **Cài đặt** tắt Camera AI hoặc dùng trực tiếp bàn phím (`A/D/W/S/J/K/H/L`).
