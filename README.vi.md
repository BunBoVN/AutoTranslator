<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/logo_banner_dark.png">
  <source media="(prefers-color-scheme: light)" srcset="assets/logo_banner_light.png">
  <img alt="AutoTranslator — Game · Video · Voice" src="assets/logo_banner_dark.png" width="520">
</picture>

### Phần Mềm Desktop Dịch Truyện Tranh, Phụ Đề Video/Game & Lồng Tiếng Việt Thời Gian Thực

**Ngôn ngữ / Language:** [🇺🇸 English](README.md) · **🇻🇳 Tiếng Việt**

[![Nền tảng](https://img.shields.io/badge/Nền%20tảng-Windows%2010%2F11-0078D6?style=flat-square&logo=windows)](https://github.com/BunBoVN/AutoTranslator)
[![Phiên bản](https://img.shields.io/badge/Phiên%20bản-v2.0.0-FF4D8D?style=flat-square)](CHANGELOG.md)
[![Python](https://img.shields.io/badge/Python-3.14-3776AB?style=flat-square&logo=python&logoColor=white)](docs/ARCHITECTURE.md)
[![Giao diện](https://img.shields.io/badge/UI-PyQt6%20%284%20Ngôn%20ngữ%29-1BD5FF?style=flat-square)](#hình-ảnh-thực-tế)
[![AI](https://img.shields.io/badge/AI-On--Device%20ONNX%20%2B%20LLM-FF9E44?style=flat-square)](docs/ARCHITECTURE.md)
[![Mã nguồn](https://img.shields.io/badge/Mã%20nguồn-Riêng%20tư%20%28Đang%20hoàn%20thiện%29-181E31?style=flat-square)](#về-mã-nguồn-dự-án)

*Dịch truyện tranh sạch chữ khớp khung bóng thoại, hiển thị phụ đề song ngữ thời gian thực và lồng tiếng Việt trực tiếp cho video YouTube & game có thoại — tối ưu chạy nhẹ hoàn toàn trên CPU, không can thiệp tiến trình game.*

</div>

---

## Tổng quan

**AutoTranslator** là ứng dụng desktop trên Windows giúp xóa bỏ rào cản ngôn ngữ khi đọc truyện tranh, xem video quốc tế và chơi game có lồng tiếng. Hệ thống được thiết kế để **đạt độ trễ thấp trên CPU laptop phổ thông (không cần GPU rời)** và **an toàn tuyệt đối với hệ thống chống gian lận (anti-cheat)** nhờ chỉ sử dụng cơ chế thu âm/hình ảnh chuẩn hệ điều hành cùng lớp phủ trong suốt xuyên chuột.

---

## Tính năng nổi bật

### 1. Dịch Truyện Tranh (Manga / Manhwa / Comic)
- **Tự động nhận diện ngôn ngữ & bố cục:** Tự nhận diện ngôn ngữ truyện gốc (**đạt 46/46 trang kiểm thử — 100%** trên bản Nhật Raw & tiếng Anh), tự xử lý trang đôi và sắp xếp đúng thứ tự đọc Manga.
- **Xóa chữ sạch & Xếp chữ ôm biên bóng thoại:** Xóa sạch thoại gốc không để lại quầng nhiễu, bảo vệ nét vẽ, khung tranh mảnh và hiệu ứng SFX, đồng thời căn dòng động khớp lòng bóng thoại để chữ không bao giờ bị tràn khung.
- **Bộ nhớ đệm cục bộ thông minh:** Xem lại các trang đã dịch chỉ mất **`~0.67 giây`**.

### 2. Phụ Đề Video/Game & Lồng Tiếng Việt Thời Gian Thực
- **Thu âm hệ thống chống vòng lặp loa:** Thu âm thanh video/game nhưng tự cô lập tiếng lồng của chính ứng dụng — kiểm chứng **0 lần lặp tiếng suốt phiên chạy liên tục hơn 10 phút**.
- **Nhận diện lai độ trễ thấp:**
  - Tự động ưu tiên phụ đề sẵn trên màn hình khi có (bỏ qua bước dịch AI nếu đã có sẵn phụ đề tiếng Việt để lồng tiếng tức thì) kèm chống đọc trùng với luồng âm thanh.
  - Nghe và dịch cuốn chiếu từng vế ổn định thay vì chờ hết câu dài, kết hợp cảm biến thị giác nhẹ trên CPU (`~2–3 ms/khung`) hỗ trợ cắt nhịp thoại nhanh hơn.
- **Lồng tiếng Việt đa tầng bền bỉ & Tự giảm âm gốc:**
  - Chuyển tầng tự động giữa giọng đọc trực tuyến và **tầng giọng tiếng Việt 100% offline**, đảm bảo **không bao giờ mất tiếng** kể cả khi gặp giới hạn tốc độ API hay mất mạng.
  - Hỗ trợ giọng **Nam (`~135 Hz`)**, **Nữ (`~212–233 Hz`)** và chế độ **Tự động khớp giới tính giọng gốc**.
  - Tự giảm âm lượng riêng ứng dụng đang phát mượt mà lúc đọc và luôn khôi phục chính xác âm lượng gốc khi dừng, thoát hoặc phục hồi sau sự cố.

### 3. Ứng dụng Desktop Hoàn Chỉnh (`v2.0.0`)
- **Giao diện tối giản hiện đại:** Giao diện launcher tối gọn 4 mục (`Trang chủ · Cài đặt · Tài khoản · Cập nhật`), 3 thẻ khởi chạy 1 chạm, thu gọn xuống khay hệ thống (System Tray), chống mở trùng tiến trình và thanh điều khiển nổi siêu gọn.
- **Hỗ trợ 4 ngôn ngữ giao diện đổi trực tiếp (`VI / EN / ZH / JA`):** 200 chuỗi bản địa hóa cho Tiếng Việt, English, 中文 và 日本語 — chuyển đổi tức thì không cần khởi động lại.
- **Tài khoản cục bộ & Trình cập nhật:** Xác thực SQLite băm mật khẩu `PBKDF2-HMAC-SHA256` (200.000 vòng + muối ngẫu nhiên), chế độ Khách dùng ngay, thống kê sử dụng cá nhân, kiểm tra phiên bản Semver và xác thực gói cập nhật bằng `SHA-256`.

---

## Kiến trúc tổng quan

```mermaid
flowchart LR
    subgraph Input["Tầng Thu Dữ Liệu (An toàn Anti-Cheat)"]
        A1["Chụp Màn Hình"]
        A2["Thu Âm Hệ Thống Cô Lập"]
        A3["Cảm Biến Phụ Đề & Nhịp Thoại"]
    end

    subgraph Core["Lõi AI Lai (CPU + Cloud)"]
        B1["Lõi Thị Giác & Xếp Chữ Truyện Tranh"]
        B2["Nhận Diện Giọng Nói Cuốn Chiếu"]
        B3["Bộ Định Tuyến Dịch Theo Ngữ Cảnh"]
    end

    subgraph Output["Tầng Hiển Thị & Giọng Đọc"]
        C1["Overlay Xuyên Chuột PyQt6"]
        C2["Lồng Tiếng Việt Đa Tầng (Online/Offline)"]
        C3["Giảm Âm Thông Minh Riêng Ứng Dụng"]
    end

    A1 --> B1 --> C1
    A1 --> A3 --> B3
    A3 -. "Tín hiệu nhịp thoại" .-> B2
    A2 --> B2 --> B3
    B3 --> C1
    B3 --> C2 --> C3
```

Xem thêm tóm tắt định hướng kỹ thuật tại [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

---

## Kết quả kiểm thử & Benchmark thực tế

Đo trực tiếp trên cấu hình laptop phổ thông (**Intel Core i7-1355U, 12 luồng, chỉ dùng CPU, Windows 11, Python 3.14**) với dữ liệu thực tế (46 trang truyện tranh Nhật/Anh, phiên chạy liên tục 60 giây – 20 phút trên video YouTube & thoại game thực tế ở trạng thái xóa trống cache):

| Hạng mục kiểm thử | Kết quả đo thực tế | Ghi chú |
| :--- | :---: | :--- |
| **Tự nhận diện ngôn ngữ truyện tranh** | **46 / 46 trang (100%)** | Bản Nhật Raw & tiếng Anh |
| **Tốc độ dịch 1 trang truyện (lạnh / lặp lại)** | **3.10s** / **0.67s** | Trung bình bản Nhật Raw; nạp lại tức thì qua cache |
| **Kiểm thử chống vòng lặp âm thanh** | **0 vòng lặp / 10.1 phút** | Phát loa thật liên tục |
| **Độ bền chống quá tải API (phiên 20 phút)** | **0 / 394 lỗi HTTP 429** | Điều tốc thích ứng; 0 câu bị bỏ |
| **Độ ổn định giọng đọc khi ép 429 / mất mạng** | **100 / 100 câu phát đủ** | Tự chuyển mượt sang giọng tiếng Việt offline |
| **Tốc độ đọc & Tần số giọng (`F0`)** | **5.1 âm tiết/s** · **135 Hz (Nam) / 212–233 Hz (Nữ)** | Tự nhiên, `0` rè/clipping, `0` đọc chồng |
| **Chi phí cảm biến nhịp thoại thị giác** | **2.2–3.0 ms/khung** | `0/361` báo nhầm trên nhân vật game che mặt |
| **Bộ kiểm thử tự động ứng dụng Desktop** | **32 / 32 ĐẠT** | Soi 16 màn hình 4 ngôn ngữ, xác thực PBKDF2, 0 rò bí mật |

---

## Hình ảnh thực tế

### Giao diện chính — Đa ngôn ngữ (`VI` · `EN` · `ZH` · `JA`)
| Tiếng Việt (`VI`) | English (`EN`) |
| :---: | :---: |
| ![Trang chủ VI](assets/preview_home_vi.png) | ![Home EN](assets/preview_home_en.png) |

| 日本語 (`JA`) | 中文 (`ZH`) |
| :---: | :---: |
| ![Home JA](assets/preview_home_ja.png) | ![Home ZH](assets/preview_home_zh.png) |

### Cài đặt tối giản & Thanh điều khiển nổi
| Trang Cài đặt | Thanh điều khiển nổi (4 ngôn ngữ) |
| :---: | :---: |
| ![Cài đặt VI](assets/preview_settings_vi.png) | ![Thanh nổi](assets/preview_floating_bar.png) |

---

## Công nghệ sử dụng

- **Ngôn ngữ & Giao diện Desktop:** Python 3.14, PyQt6 (vẽ tùy biến, overlay xuyên chuột, khay hệ thống, chống mở trùng IPC)
- **AI Chạy Cục Bộ & Thị Giác:** ONNX Runtime (mô hình lượng tử hóa INT8), OpenCV, Thị giác máy tính & OCR
- **Âm Thanh & Giọng Nói:** Windows Audio APIs, Nhận diện giọng nói cuốn chiếu, Tổng hợp giọng tiếng Việt trực tuyến & ngoại tuyến
- **Dịch Thuật & Lưu Trữ:** LLM REST APIs (điều tốc thích ứng & chuyển tầng dự phòng), SQLite (`PBKDF2-HMAC-SHA256`), bộ nhớ đệm ghi nguyên tử

---

## Mã nguồn mẫu công khai

Một số module hạ tầng sạch và bản đặc tả giao diện kiến trúc được công khai ngay tại đây để nhà tuyển dụng và kỹ sư đánh giá phong cách lập trình, tư duy bảo mật và cách tổ chức hệ thống (trong khi các lõi AI độc quyền vẫn được giữ kín):

| Tệp | Vai trò | Điểm kỹ thuật nổi bật |
| :--- | :--- | :--- |
| [public_modules/contracts.py](public_modules/contracts.py) | Giao diện Kiến trúc | Khai báo `typing.Protocol` & `TypedDict` kết nối giữa các tầng hệ thống |
| [public_modules/tai_khoan.py](public_modules/tai_khoan.py) | Tài khoản & Xác thực | SQLite cục bộ, băm `PBKDF2-HMAC-SHA256` (200.000 vòng + muối 16B), chế độ Khách & thống kê |
| [public_modules/cap_nhat.py](public_modules/cap_nhat.py) | Trình cập nhật phiên bản | So sánh Semver, GitHub Releases API, tải ZIP kiểm tra `SHA-256` & bảo toàn cấu hình |
| [public_modules/i18n.py](public_modules/i18n.py) | Đa ngôn ngữ 4 thứ tiếng | 200 khóa × 4 ngôn ngữ (`VI/EN/ZH/JA`), cập nhật giao diện trực tiếp, ghi cấu hình nguyên tử |
| [public_modules/tao_shortcut.py](public_modules/tao_shortcut.py) | Tích hợp Desktop Windows | Dò Desktop Unicode qua Win32 `SHGetFolderPathW`, tạo shortcut COM & làm mới cache icon |
| [cau_hinh_ai.example.json](cau_hinh_ai.example.json) | Cấu trúc cấu hình mẫu | File mẫu cấu hình JSON sạch (không chứa bất kỳ khóa bí mật nào) |

## Về mã nguồn dự án

> **Dành cho Nhà tuyển dụng & Hội đồng đánh giá:**
> Các lõi AI xử lý và giao diện ứng dụng của **AutoTranslator** hiện được lưu trữ trong **kho riêng tư (Private Repository)** trong giai đoạn hoàn thiện đóng gói sản phẩm.
> Mình luôn sẵn sàng **demo trực tiếp sản phẩm chạy thực tế, trình bày chi tiết giải pháp kỹ thuật và trao đổi mã nguồn** trong buổi phỏng vấn — vui lòng liên hệ qua GitHub ([@BunBoVN](https://github.com/BunBoVN)) hoặc email hiển thị trên trang cá nhân.

---

<div align="center">
  Phát triển bởi <a href="https://github.com/BunBoVN"><strong>BunBo (BunBoVN)</strong></a>
</div>
