# -*- coding: utf-8 -*-
"""
Hệ thống đa ngôn ngữ giao diện (i18n) cho AutoTranslator.
Hỗ trợ 4 ngôn ngữ: Tiếng Việt (vi), English (en), 中文 (zh), 日本語 (ja).
- Lưu lựa chọn ngôn ngữ vào cau_hinh_ai.json dưới khóa "ngon_ngu_ui" bằng ghi nguyên tử
  (tuyệt đối không làm mất hay ghi đè api_key và các cấu hình hiện có).
- Phát sự kiện tới các listener đã đăng ký để cập nhật toàn bộ giao diện tức thì.
"""

import inspect
import json
import os
import threading

_THU_MUC_GOC = os.path.dirname(os.path.abspath(__file__))
_FILE_CAU_HINH = os.path.join(_THU_MUC_GOC, "cau_hinh_ai.json")

NGON_NGU_MAC_DINH = "vi"
NGON_NGU_HO_TRO = [
    ("vi", "Tiếng Việt"),
    ("en", "English"),
    ("zh", "中文"),
    ("ja", "日本語"),
]
MA_NGON_NGU_HO_TRO = tuple(ma for ma, _ in NGON_NGU_HO_TRO)

# Danh sách font ưu tiên cho từng ngôn ngữ trên Windows để tránh vỡ chữ Hoa/Nhật/Việt
FONT_THEO_NGON_NGU = {
    "vi": ["Segoe UI Variable", "Segoe UI", "Tahoma", "Arial"],
    "en": ["Segoe UI Variable", "Segoe UI", "Arial"],
    "zh": ["Microsoft YaHei UI", "Microsoft YaHei", "Segoe UI", "SimHei"],
    "ja": ["Yu Gothic UI", "Meiryo UI", "Meiryo", "Segoe UI"],
}

# ==============================================================================
# TỪ ĐIỂN 4 NGÔN NGỮ (vi / en / zh / ja) - ĐỒNG BỘ 100% KHÓA, VĂN PHONG BẢN NGỮ
# ==============================================================================
TU_DIEN = {
    "vi": {
        # Chung & thương hiệu
        "app.ten": "AutoTranslator",
        "app.khau_hieu": "GAME · VIDEO · VOICE",
        "app.mo_ta_ngan": "Dịch truyện tranh, phụ đề & lồng tiếng realtime",
        "app.phien_ban": "Phiên bản {ver}",
        "chung.bat": "Bật",
        "chung.tat": "Tắt",
        "chung.dang_chay": "Đang chạy",
        "chung.san_sang": "Sẵn sàng",
        "chung.tam_dung": "Tạm dừng",
        "chung.luu": "Lưu",
        "chung.huy": "Hủy",
        "chung.dong": "Đóng",
        "chung.ap_dung": "Áp dụng",
        "chung.thu_lai": "Thử lại",
        "chung.xac_nhan": "Xác nhận",
        "chung.thanh_cong": "Thành công",
        "chung.loi": "Lỗi",
        "chung.canh_bao": "Cảnh báo",
        "chung.dang_xu_ly": "Đang xử lý...",
        "chung.co": "Có",
        "chung.khong": "Không",
        "chung.mo_rong": "Mở rộng",
        "chung.thu_gon": "Thu gọn",

        # Thanh điều hướng
        "nav.trang_chu": "Trang chủ",
        "nav.cai_dat": "Cài đặt",
        "nav.tai_khoan": "Tài khoản",
        "nav.cap_nhat": "Cập nhật",
        "nav.thu_nho_tray": "Thu xuống khay",
        "nav.mo_thanh_noi": "Thanh nổi",

        # Trang chủ (Dashboard)
        "home.chao_mung": "Xin chào, {ten}",
        "home.chao_khach": "Sẵn sàng dịch mọi khung hình & âm thanh",
        "home.banner_khach": "Đăng nhập hoặc đăng ký để lưu hồ sơ và thống kê sử dụng.",
        "home.nut_dang_nhap_ngay": "Đăng nhập / Đăng ký",
        "home.chip_ai_san_sang": "AI sẵn sàng",
        "home.chip_ai_mien_phi": "Chế độ miễn phí",
        "home.chip_giong_offline": "Giọng offline sẵn sàng",
        "home.chip_giong_thieu": "Chưa có giọng offline",
        "home.the_truyen_tieu_de": "Dịch Truyện Tranh",
        "home.the_truyen_mo_ta": "Tự phát hiện bóng thoại Manga/Manhwa và vẽ lại lời thoại mượt mà.",
        "home.the_truyen_nut_bat": "Bắt đầu đọc truyện",
        "home.the_truyen_nut_tat": "Dừng đọc truyện",
        "home.the_truyen_nguon_auto": "Tự động",
        "home.the_truyen_nguon_cjk": "Nhật / Hàn / Trung",
        "home.the_truyen_nguon_en": "Tiếng Anh",
        "home.the_phude_tieu_de": "Phụ Đề Video & Game",
        "home.the_phude_mo_ta": "Nghe âm thanh hệ thống realtime, hiện phụ đề cho YouTube, phim & game.",
        "home.the_phude_nut_bat": "Bật Phụ Đề Âm Thanh",
        "home.the_phude_nut_tat": "Tắt Phụ Đề Âm Thanh",
        "home.the_phude_link_ocr": "Dịch chữ trên video (F6)",
        "home.the_phude_nut_ocr_tat": "Tắt dịch chữ video (F6)",
        "home.the_longtieng_tieu_de": "Lồng Tiếng Realtime",
        "home.the_longtieng_mo_ta": "Dịch và lồng tiếng trực tiếp, tự giảm nhẹ tiếng gốc để nghe rõ lời.",
        "home.the_longtieng_nut_bat": "Bật Lồng Tiếng",
        "home.the_longtieng_nut_tat": "Tắt Lồng Tiếng",
        "home.thong_ke_truyen": "Trang truyện",
        "home.thong_ke_phude": "Câu phụ đề",
        "home.thong_ke_longtieng": "Câu lồng tiếng",
        "home.nut_phim_tat": "Phím tắt",
        "home.tieu_de_phim_tat": "Bảng phím tắt nhanh",
        "home.noi_dung_phim_tat": (
            "F8 — Bật / Tắt dịch truyện tranh\n"
            "F9 — Tạm ẩn / Hiện lớp dịch\n"
            "F6 — Dịch chữ trên vùng video (OCR)\n"
            "F7 — Bật / Tắt phụ đề âm thanh\n"
            "Ctrl+Shift+D — Bật / Tắt lồng tiếng realtime\n"
            "Ctrl+Shift+P — Tạm dừng / Tiếp tục\n"
            "F10 — Đóng chế độ đang chạy"
        ),

        # Thanh điều khiển nổi
        "bar.trang_chu": "Trang chủ",
        "bar.truyen": "Truyện",
        "bar.truyen_dang_bat": "Đang đọc truyện",
        "bar.video": "Video",
        "bar.video_dang_bat": "Đang dịch video",
        "bar.phude": "Phụ đề",
        "bar.phude_dang_bat": "Đang phụ đề",
        "bar.longtieng": "Lồng tiếng",
        "bar.longtieng_dang_bat": "Đang lồng tiếng",
        "bar.tam_dung": "Tạm dừng",
        "bar.tiep_tuc": "Tiếp tục",
        "bar.cai_dat": "Cài đặt",
        "bar.dong_tat_ca": "Tắt",
        "bar.tt_san_sang": "Sẵn sàng",
        "bar.tt_dang_nghe": "Đang nghe...",
        "bar.tt_dang_dich": "Đang dịch...",
        "bar.tt_dang_doc": "Đang đọc...",
        "bar.tt_tam_dung": "Tạm dừng",
        "bar.tt_phu_de_mh": "Phụ đề màn hình",
        "bar.tt_cuon_chieu": "Cuốn chiếu",
        "bar.tip_trang_chu": "Mở lại cửa sổ chính AutoTranslator",
        "bar.tip_truyen": "Bật/Tắt dịch truyện tranh (F8)",
        "bar.tip_video": "Bật/Tắt dịch chữ trên video (F6)",
        "bar.tip_phude": "Bật/Tắt phụ đề âm thanh realtime (F7)",
        "bar.tip_longtieng": "Bật/Tắt lồng tiếng realtime (Ctrl+Shift+D)",
        "bar.tip_cai_dat": "Mở Cài đặt nhanh",
        "bar.tip_thoat": "Ẩn thanh nổi / Tắt chế độ",

        # Cài đặt
        "settings.tieu_de": "Cài đặt",
        "settings.khoi_ngon_ngu": "Ngôn ngữ phần mềm",
        "settings.mo_ta_ngon_ngu": "Đổi toàn bộ giao diện ngay lập tức, không cần khởi động lại.",
        "settings.khoi_giong_noi": "Giọng nói & Lồng tiếng",
        "settings.giong_doc": "Giọng đọc",
        "settings.giong_auto": "Tự động",
        "settings.giong_nu": "Nữ (Miền Nam)",
        "settings.giong_nam": "Nam (Miền Bắc)",
        "settings.giong_nu_ngan": "Nữ",
        "settings.giong_nam_ngan": "Nam",
        "settings.ngu_canh": "Nội dung",
        "settings.ngu_canh_auto": "Tự động",
        "settings.ngu_canh_video": "Video / YouTube",
        "settings.ngu_canh_game": "Game",
        "settings.ngu_canh_phim": "Phim / Anime",
        "settings.ngon_ngu_nghe": "Ngôn ngữ nghe",
        "settings.ngon_ngu_nghe_auto": "Tự nhận diện",
        "settings.ngon_ngu_nghe_en": "Tiếng Anh",
        "settings.ngon_ngu_nghe_ja": "Tiếng Nhật",
        "settings.ngon_ngu_nghe_zh": "Tiếng Trung",
        "settings.ngon_ngu_nghe_ko": "Tiếng Hàn",
        "settings.giam_tieng_goc": "Giảm tiếng gốc khi lồng tiếng",
        "settings.song_ngu": "Hiện phụ đề song ngữ (gốc + dịch)",
        "settings.uu_tien_phu_de_mh": "Tự động đọc & dịch phụ đề trên màn hình (nhanh nhất cho Game/YouTube)",
        "settings.cuon_chieu_mat_moi": "Dịch cuốn chiếu & hỗ trợ nhận diện mặt/môi (giảm trễ video nói nhanh)",
        "settings.tip_phu_de_mh": "Tự quét phụ đề hiển thị sẵn ở đáy màn hình để dịch và đọc ngay, tự chống đọc lặp với âm thanh loa.",
        "settings.tip_cuon_chieu": "Chốt dịch từng vế ngay khi đang nói và kết hợp cảm biến khép miệng để giảm độ trễ lồng tiếng.",
        "settings.khoi_ai": "Kết nối AI",
        "settings.che_do_dich": "Chế độ dịch",
        "settings.nha_cung_cap": "Nhà cung cấp",
        "settings.api_key": "API Key",
        "settings.api_key_placeholder": "Nhập API Key (chỉ lưu cục bộ trên máy)",
        "settings.hien_key": "Hiện",
        "settings.an_key": "Ẩn",
        "settings.model": "Model",
        "settings.kiem_tra_ai": "Kiểm tra AI",
        "settings.ai_ok": "Kết nối AI thành công!",
        "settings.ai_loi": "Chưa kết nối được AI: {loi}",
        "settings.nang_cao": "Tùy chỉnh nâng cao",
        "settings.backend_asr": "Bộ nhận diện giọng nói (ASR)",
        "settings.thiet_bi_loa": "Thiết bị âm thanh",
        "settings.thiet_bi_mac_dinh": "Mặc định hệ thống",
        "settings.toc_do_doc": "Tốc độ đọc",
        "settings.co_chu_phude": "Cỡ chữ phụ đề",
        "settings.tu_an_phude": "Tự ẩn phụ đề sau (giây)",
        "settings.huong_doc": "Hướng đọc truyện",
        "settings.huong_manga": "Manga (Phải → Trái)",
        "settings.huong_webtoon": "Webtoon (Trên → Dưới)",
        "settings.kieu_chu": "Font chữ truyện",
        "settings.tao_shortcut": "Tạo lại biểu tượng Desktop",
        "settings.da_luu": "Đã lưu cài đặt!",
        "settings.xoa_bo_nho_series": "Xóa bộ nhớ ngữ cảnh truyện",

        # Tài khoản
        "account.tieu_de": "Tài khoản",
        "account.tab_dang_nhap": "Đăng nhập",
        "account.tab_dang_ky": "Đăng ký",
        "account.ten_hoac_email": "Tên đăng nhập hoặc Email",
        "account.ten_dang_nhap": "Tên đăng nhập",
        "account.ten_hien_thi": "Tên hiển thị",
        "account.email": "Email (tùy chọn)",
        "account.mat_khau": "Mật khẩu",
        "account.xac_nhan_mat_khau": "Nhập lại mật khẩu",
        "account.ghi_nho": "Ghi nhớ đăng nhập",
        "account.nut_dang_nhap": "Đăng nhập",
        "account.nut_dang_ky": "Tạo tài khoản",
        "account.nut_dung_khach": "Tiếp tục với chế độ Khách",
        "account.khach_ten": "Khách",
        "account.khach_nhan": "Chế độ Khách · Cục bộ",
        "account.thanh_vien_nhan": "Thành viên AutoTranslator",
        "account.ngay_tham_gia": "Tham gia: {ngay}",
        "account.ho_so_tieu_de": "Hồ sơ cá nhân",
        "account.cap_nhat_ho_so": "Lưu hồ sơ",
        "account.doi_mat_khau": "Đổi mật khẩu",
        "account.mat_khau_cu": "Mật khẩu hiện tại",
        "account.mat_khau_moi": "Mật khẩu mới",
        "account.dang_xuat": "Đăng xuất",
        "account.mau_avatar": "Màu thẻ đại diện",
        "account.thong_ke_tieu_de": "Thống kê sử dụng",
        "account.loi_khong_khop_mk": "Mật khẩu nhập lại không khớp.",
        "account.tb_dang_nhap_ok": "Đăng nhập thành công!",
        "account.tb_dang_ky_ok": "Tạo tài khoản thành công!",
        "account.tb_doi_mk_ok": "Đổi mật khẩu thành công!",
        "account.tb_luu_ho_so_ok": "Đã cập nhật hồ sơ!",
        "account.tb_dang_xuat": "Đã đăng xuất.",

        # Cập nhật
        "update.tieu_de": "Cập nhật phiên bản",
        "update.phien_ban_hien_tai": "Phiên bản hiện tại",
        "update.nut_kiem_tra": "Kiểm tra cập nhật",
        "update.dang_kiem_tra": "Đang kiểm tra bản phát hành mới...",
        "update.nut_cap_nhat": "Cập nhật ngay",
        "update.dang_cap_nhat": "Đang tải và áp dụng bản cập nhật...",
        "update.tt_moi_nhat": "Bạn đang sử dụng phiên bản mới nhất ({ver}).",
        "update.tt_co_ban_moi": "Có phiên bản mới {ver} (hiện tại: {cur}).",
        "update.tt_repo_rieng_tu": "Kho mã nguồn ở chế độ riêng tư. Nhập GitHub Token để kiểm tra.",
        "update.tt_khong_co_release": "Chưa có bản phát hành chính thức nào trên kho.",
        "update.tt_loi_mang": "Không kết nối được máy chủ cập nhật. Vui lòng kiểm tra mạng.",
        "update.tt_cap_nhat_ok": "Cập nhật hoàn tất! Hãy khởi động lại ứng dụng.",
        "update.tt_cap_nhat_loi": "Không thể cập nhật: {loi}",
        "update.token_tuy_chon": "GitHub Token (chỉ cần nếu kho ở chế độ riêng tư)",
        "update.token_placeholder": "Dán Personal Access Token (không lưu xuống đĩa)",
        "update.lich_su_phien_ban": "Lịch sử phiên bản",
        "update.shortcut_tieu_de": "Biểu tượng màn hình chính",
        "update.shortcut_nut": "Tạo biểu tượng trên Desktop",
        "update.shortcut_ok": "Đã tạo biểu tượng AutoTranslator trên Desktop!",
        "update.shortcut_loi": "Không tạo được biểu tượng Desktop: {loi}",

        # Khay hệ thống
        "tray.mo_cua_so": "Mở AutoTranslator",
        "tray.truyen": "Dịch Truyện Tranh (F8)",
        "tray.phude": "Phụ Đề Âm Thanh (F7)",
        "tray.longtieng": "Lồng Tiếng Realtime",
        "tray.thanh_noi": "Hiện / Ẩn thanh nổi",
        "tray.thoat": "Thoát ứng dụng",
        "tray.thong_bao_thu_nho": "AutoTranslator vẫn đang hoạt động dưới khay hệ thống.",

        # Lỗi & thông báo
        "err.thieu_api_key": "Chưa cấu hình API Key AI (ứng dụng vẫn chạy được chế độ Miễn phí).",
        "err.mang": "Lỗi kết nối mạng, vui lòng thử lại.",
        "err.chung": "Đã xảy ra lỗi: {loi}",
    },

    "en": {
        # Common & Brand
        "app.ten": "AutoTranslator",
        "app.khau_hieu": "GAME · VIDEO · VOICE",
        "app.mo_ta_ngan": "Real-time manga, subtitle & voice dubbing translator",
        "app.phien_ban": "Version {ver}",
        "chung.bat": "On",
        "chung.tat": "Off",
        "chung.dang_chay": "Running",
        "chung.san_sang": "Ready",
        "chung.tam_dung": "Paused",
        "chung.luu": "Save",
        "chung.huy": "Cancel",
        "chung.dong": "Close",
        "chung.ap_dung": "Apply",
        "chung.thu_lai": "Retry",
        "chung.xac_nhan": "Confirm",
        "chung.thanh_cong": "Success",
        "chung.loi": "Error",
        "chung.canh_bao": "Warning",
        "chung.dang_xu_ly": "Processing...",
        "chung.co": "Yes",
        "chung.khong": "No",
        "chung.mo_rong": "Expand",
        "chung.thu_gon": "Collapse",

        # Navigation
        "nav.trang_chu": "Home",
        "nav.cai_dat": "Settings",
        "nav.tai_khoan": "Account",
        "nav.cap_nhat": "Updates",
        "nav.thu_nho_tray": "Minimize to Tray",
        "nav.mo_thanh_noi": "Floating Bar",

        # Dashboard
        "home.chao_mung": "Welcome back, {ten}",
        "home.chao_khach": "Ready to translate every frame & voice",
        "home.banner_khach": "Sign in or create an account to save your profile and usage stats.",
        "home.nut_dang_nhap_ngay": "Sign In / Sign Up",
        "home.chip_ai_san_sang": "AI Ready",
        "home.chip_ai_mien_phi": "Free Mode",
        "home.chip_giong_offline": "Offline Voice Ready",
        "home.chip_giong_thieu": "Offline Voice Missing",
        "home.the_truyen_tieu_de": "Manga Translator",
        "home.the_truyen_mo_ta": "Auto-detect speech bubbles in manga/manhwa and typeset translations cleanly.",
        "home.the_truyen_nut_bat": "Start Reading Manga",
        "home.the_truyen_nut_tat": "Stop Manga Mode",
        "home.the_truyen_nguon_auto": "Auto",
        "home.the_truyen_nguon_cjk": "JP / KR / CN",
        "home.the_truyen_nguon_en": "English",
        "home.the_phude_tieu_de": "Video & Game Subtitles",
        "home.the_phude_mo_ta": "Listen to system audio live and display smooth subtitles for videos & games.",
        "home.the_phude_nut_bat": "Start Live Subtitles",
        "home.the_phude_nut_tat": "Stop Live Subtitles",
        "home.the_phude_link_ocr": "Or translate video text (F6)",
        "home.the_phude_nut_ocr_tat": "Stop Video OCR (F6)",
        "home.the_longtieng_tieu_de": "Real-Time Dubbing",
        "home.the_longtieng_mo_ta": "Translate and voice-dub live while gently ducking original audio.",
        "home.the_longtieng_nut_bat": "Start Live Dubbing",
        "home.the_longtieng_nut_tat": "Stop Live Dubbing",
        "home.thong_ke_truyen": "Manga Pages",
        "home.thong_ke_phude": "Subtitles",
        "home.thong_ke_longtieng": "Dubbed Lines",
        "home.nut_phim_tat": "Shortcuts",
        "home.tieu_de_phim_tat": "Keyboard Shortcuts",
        "home.noi_dung_phim_tat": (
            "F8 — Toggle Manga Translation\n"
            "F9 — Hide / Show Overlay\n"
            "F6 — Toggle Video Text OCR\n"
            "F7 — Toggle Audio Subtitles\n"
            "Ctrl+Shift+D — Toggle Live Dubbing\n"
            "Ctrl+Shift+P — Pause / Resume\n"
            "F10 — Stop Active Mode"
        ),

        # Floating Bar
        "bar.trang_chu": "Home",
        "bar.truyen": "Manga",
        "bar.truyen_dang_bat": "Manga Active",
        "bar.video": "Video",
        "bar.video_dang_bat": "Video Active",
        "bar.phude": "Subtitles",
        "bar.phude_dang_bat": "Subtitles On",
        "bar.longtieng": "Dubbing",
        "bar.longtieng_dang_bat": "Dubbing On",
        "bar.tam_dung": "Pause",
        "bar.tiep_tuc": "Resume",
        "bar.cai_dat": "Settings",
        "bar.dong_tat_ca": "Stop",
        "bar.tt_san_sang": "Ready",
        "bar.tt_dang_nghe": "Listening...",
        "bar.tt_dang_dich": "Translating...",
        "bar.tt_dang_doc": "Speaking...",
        "bar.tt_tam_dung": "Paused",
        "bar.tt_phu_de_mh": "Screen Sub",
        "bar.tt_cuon_chieu": "Streaming",
        "bar.tip_trang_chu": "Open AutoTranslator main window",
        "bar.tip_truyen": "Toggle Manga Translator (F8)",
        "bar.tip_video": "Toggle Video OCR Translator (F6)",
        "bar.tip_phude": "Toggle Real-Time Audio Subtitles (F7)",
        "bar.tip_longtieng": "Toggle Real-Time Dubbing (Ctrl+Shift+D)",
        "bar.tip_cai_dat": "Open Quick Settings",
        "bar.tip_thoat": "Hide Bar / Stop Mode",

        # Settings
        "settings.tieu_de": "Settings",
        "settings.khoi_ngon_ngu": "App Language",
        "settings.mo_ta_ngon_ngu": "Switch the entire interface immediately without restarting.",
        "settings.khoi_giong_noi": "Voice & Dubbing",
        "settings.giong_doc": "Dubbing Voice",
        "settings.giong_auto": "Auto",
        "settings.giong_nu": "Female (Southern VN)",
        "settings.giong_nam": "Male (Northern VN)",
        "settings.giong_nu_ngan": "Female",
        "settings.giong_nam_ngan": "Male",
        "settings.ngu_canh": "Content Type",
        "settings.ngu_canh_auto": "Auto",
        "settings.ngu_canh_video": "Video / YouTube",
        "settings.ngu_canh_game": "Game",
        "settings.ngu_canh_phim": "Movie / Anime",
        "settings.ngon_ngu_nghe": "Spoken Language",
        "settings.ngon_ngu_nghe_auto": "Auto-detect",
        "settings.ngon_ngu_nghe_en": "English",
        "settings.ngon_ngu_nghe_ja": "Japanese",
        "settings.ngon_ngu_nghe_zh": "Chinese",
        "settings.ngon_ngu_nghe_ko": "Korean",
        "settings.giam_tieng_goc": "Duck original audio during dubbing",
        "settings.song_ngu": "Show bilingual subtitles (original + translated)",
        "settings.uu_tien_phu_de_mh": "Auto-read & translate on-screen subtitles (fastest for Games/YouTube)",
        "settings.cuon_chieu_mat_moi": "Streaming clauses & face/lip detection (lower latency for fast speech)",
        "settings.tip_phu_de_mh": "Scans on-screen subtitles at the bottom for instant translation and dubbing with automatic speaker deduplication.",
        "settings.tip_cuon_chieu": "Commits clauses while speaking and uses lip-closure sensing to cut dubbing latency.",
        "settings.khoi_ai": "AI Connection",
        "settings.che_do_dich": "Translation Mode",
        "settings.nha_cung_cap": "Provider",
        "settings.api_key": "API Key",
        "settings.api_key_placeholder": "Enter API Key (stored locally only)",
        "settings.hien_key": "Show",
        "settings.an_key": "Hide",
        "settings.model": "Model",
        "settings.kiem_tra_ai": "Test AI",
        "settings.ai_ok": "AI connection succeeded!",
        "settings.ai_loi": "AI connection failed: {loi}",
        "settings.nang_cao": "Advanced Options",
        "settings.backend_asr": "Speech Engine (ASR)",
        "settings.thiet_bi_loa": "Audio Device",
        "settings.thiet_bi_mac_dinh": "System Default",
        "settings.toc_do_doc": "Speech Speed",
        "settings.co_chu_phude": "Subtitle Font Size",
        "settings.tu_an_phude": "Auto-hide subtitles after (sec)",
        "settings.huong_doc": "Reading Direction",
        "settings.huong_manga": "Manga (Right → Left)",
        "settings.huong_webtoon": "Webtoon (Top → Bottom)",
        "settings.kieu_chu": "Manga Font",
        "settings.tao_shortcut": "Recreate Desktop Icon",
        "settings.da_luu": "Settings saved!",
        "settings.xoa_bo_nho_series": "Clear Manga Series Memory",

        # Account
        "account.tieu_de": "Account",
        "account.tab_dang_nhap": "Sign In",
        "account.tab_dang_ky": "Sign Up",
        "account.ten_hoac_email": "Username or Email",
        "account.ten_dang_nhap": "Username",
        "account.ten_hien_thi": "Display Name",
        "account.email": "Email (optional)",
        "account.mat_khau": "Password",
        "account.xac_nhan_mat_khau": "Confirm Password",
        "account.ghi_nho": "Keep me signed in",
        "account.nut_dang_nhap": "Sign In",
        "account.nut_dang_ky": "Create Account",
        "account.nut_dung_khach": "Continue as Guest",
        "account.khach_ten": "Guest",
        "account.khach_nhan": "Guest Mode · Local",
        "account.thanh_vien_nhan": "AutoTranslator Member",
        "account.ngay_tham_gia": "Joined: {ngay}",
        "account.ho_so_tieu_de": "Profile",
        "account.cap_nhat_ho_so": "Save Profile",
        "account.doi_mat_khau": "Change Password",
        "account.mat_khau_cu": "Current Password",
        "account.mat_khau_moi": "New Password",
        "account.dang_xuat": "Sign Out",
        "account.mau_avatar": "Avatar Accent",
        "account.thong_ke_tieu_de": "Usage Statistics",
        "account.loi_khong_khop_mk": "Passwords do not match.",
        "account.tb_dang_nhap_ok": "Signed in successfully!",
        "account.tb_dang_ky_ok": "Account created successfully!",
        "account.tb_doi_mk_ok": "Password updated!",
        "account.tb_luu_ho_so_ok": "Profile saved!",
        "account.tb_dang_xuat": "Signed out.",

        # Updates
        "update.tieu_de": "Software Updates",
        "update.phien_ban_hien_tai": "Current Version",
        "update.nut_kiem_tra": "Check for Updates",
        "update.dang_kiem_tra": "Checking for new releases...",
        "update.nut_cap_nhat": "Update Now",
        "update.dang_cap_nhat": "Downloading and installing update...",
        "update.tt_moi_nhat": "You are up to date ({ver}).",
        "update.tt_co_ban_moi": "Version {ver} is available! (Current: {cur})",
        "update.tt_repo_rieng_tu": "Repository is private. Enter a GitHub Token to check.",
        "update.tt_khong_co_release": "No official release has been published yet.",
        "update.tt_loi_mang": "Could not reach the update server. Check your connection.",
        "update.tt_cap_nhat_ok": "Update complete! Please restart the app.",
        "update.tt_cap_nhat_loi": "Update failed: {loi}",
        "update.token_tuy_chon": "GitHub Token (only needed for private repos)",
        "update.token_placeholder": "Paste Personal Access Token (never saved to disk)",
        "update.lich_su_phien_ban": "Release Notes",
        "update.shortcut_tieu_de": "Desktop Shortcut",
        "update.shortcut_nut": "Create Desktop Icon",
        "update.shortcut_ok": "Desktop icon created for AutoTranslator!",
        "update.shortcut_loi": "Failed to create Desktop icon: {loi}",

        # System Tray
        "tray.mo_cua_so": "Open AutoTranslator",
        "tray.truyen": "Manga Translator (F8)",
        "tray.phude": "Live Audio Subtitles (F7)",
        "tray.longtieng": "Real-Time Dubbing",
        "tray.thanh_noi": "Show / Hide Floating Bar",
        "tray.thoat": "Quit",
        "tray.thong_bao_thu_nho": "AutoTranslator is still running in the system tray.",

        # Errors & Tips
        "err.thieu_api_key": "No AI API Key configured (Free Mode is still available).",
        "err.mang": "Network error. Please try again.",
        "err.chung": "An error occurred: {loi}",
    },

    "zh": {
        # 通用与品牌
        "app.ten": "AutoTranslator",
        "app.khau_hieu": "GAME · VIDEO · VOICE",
        "app.mo_ta_ngan": "实时漫画翻译、视频字幕与语音配音工具",
        "app.phien_ban": "版本 {ver}",
        "chung.bat": "开启",
        "chung.tat": "关闭",
        "chung.dang_chay": "运行中",
        "chung.san_sang": "就绪",
        "chung.tam_dung": "已暂停",
        "chung.luu": "保存",
        "chung.huy": "取消",
        "chung.dong": "关闭",
        "chung.ap_dung": "应用",
        "chung.thu_lai": "重试",
        "chung.xac_nhan": "确认",
        "chung.thanh_cong": "成功",
        "chung.loi": "错误",
        "chung.canh_bao": "警告",
        "chung.dang_xu_ly": "处理中...",
        "chung.co": "是",
        "chung.khong": "否",
        "chung.mo_rong": "展开",
        "chung.thu_gon": "收起",

        # 导航
        "nav.trang_chu": "首页",
        "nav.cai_dat": "设置",
        "nav.tai_khoan": "账号",
        "nav.cap_nhat": "更新",
        "nav.thu_nho_tray": "最小化到托盘",
        "nav.mo_thanh_noi": "悬浮控制条",

        # 首页
        "home.chao_mung": "欢迎回来，{ten}",
        "home.chao_khach": "准备就绪，随时实时翻译每一帧与语音",
        "home.banner_khach": "登录或注册账号以保存个人资料与使用统计。",
        "home.nut_dang_nhap_ngay": "登录 / 注册",
        "home.chip_ai_san_sang": "AI 已就绪",
        "home.chip_ai_mien_phi": "免费模式",
        "home.chip_giong_offline": "离线语音就绪",
        "home.chip_giong_thieu": "缺少离线语音",
        "home.the_truyen_tieu_de": "漫画翻译",
        "home.the_truyen_mo_ta": "自动识别漫画气泡并自然嵌字，阅读更流畅。",
        "home.the_truyen_nut_bat": "开始读漫画",
        "home.the_truyen_nut_tat": "停止漫画翻译",
        "home.the_truyen_nguon_auto": "自动检测",
        "home.the_truyen_nguon_cjk": "日 / 韩 / 中",
        "home.the_truyen_nguon_en": "英语",
        "home.the_phude_tieu_de": "视频与游戏字幕",
        "home.the_phude_mo_ta": "实时监听系统音频，为视频、影视和游戏呈现流畅字幕。",
        "home.the_phude_nut_bat": "开启实时字幕",
        "home.the_phude_nut_tat": "关闭实时字幕",
        "home.the_phude_link_ocr": "或识别视频画面文字 (F6)",
        "home.the_phude_nut_ocr_tat": "关闭画面识别 (F6)",
        "home.the_longtieng_tieu_de": "实时配音",
        "home.the_longtieng_mo_ta": "实时翻译并语音播报，自动轻度压低原声以听清译文。",
        "home.the_longtieng_nut_bat": "开启实时配音",
        "home.the_longtieng_nut_tat": "关闭实时配音",
        "home.thong_ke_truyen": "漫画页数",
        "home.thong_ke_phude": "字幕句数",
        "home.thong_ke_longtieng": "配音句数",
        "home.nut_phim_tat": "快捷键",
        "home.tieu_de_phim_tat": "快捷键一览",
        "home.noi_dung_phim_tat": (
            "F8 — 开启 / 关闭漫画翻译\n"
            "F9 — 隐藏 / 显示翻译层\n"
            "F6 — 开启 / 关闭视频文字识别\n"
            "F7 — 开启 / 关闭音频实时字幕\n"
            "Ctrl+Shift+D — 开启 / 关闭实时配音\n"
            "Ctrl+Shift+P — 暂停 / 继续\n"
            "F10 — 停止当前模式"
        ),

        # 悬浮控制条
        "bar.trang_chu": "主界面",
        "bar.truyen": "漫画",
        "bar.truyen_dang_bat": "漫画翻译中",
        "bar.video": "视频",
        "bar.video_dang_bat": "视频识别中",
        "bar.phude": "字幕",
        "bar.phude_dang_bat": "字幕已开启",
        "bar.longtieng": "配音",
        "bar.longtieng_dang_bat": "配音已开启",
        "bar.tam_dung": "暂停",
        "bar.tiep_tuc": "继续",
        "bar.cai_dat": "设置",
        "bar.dong_tat_ca": "停止",
        "bar.tt_san_sang": "就绪",
        "bar.tt_dang_nghe": "聆听中...",
        "bar.tt_dang_dich": "翻译中...",
        "bar.tt_dang_doc": "朗读中...",
        "bar.tt_tam_dung": "已暂停",
        "bar.tt_phu_de_mh": "屏幕字幕",
        "bar.tt_cuon_chieu": "流式",
        "bar.tip_trang_chu": "打开 AutoTranslator 主窗口",
        "bar.tip_truyen": "切换漫画翻译 (F8)",
        "bar.tip_video": "切换视频画面文字识别 (F6)",
        "bar.tip_phude": "切换实时音频字幕 (F7)",
        "bar.tip_longtieng": "切换实时配音 (Ctrl+Shift+D)",
        "bar.tip_cai_dat": "打开快捷设置",
        "bar.tip_thoat": "隐藏悬浮条 / 停止模式",

        # 设置
        "settings.tieu_de": "应用设置",
        "settings.khoi_ngon_ngu": "界面语言",
        "settings.mo_ta_ngon_ngu": "立即切换全应用语言，无需重启。",
        "settings.khoi_giong_noi": "语音与配音",
        "settings.giong_doc": "配音音色",
        "settings.giong_auto": "自动",
        "settings.giong_nu": "女声（越南南方）",
        "settings.giong_nam": "男声（越南北方）",
        "settings.giong_nu_ngan": "女声",
        "settings.giong_nam_ngan": "男声",
        "settings.ngu_canh": "内容场景",
        "settings.ngu_canh_auto": "自动",
        "settings.ngu_canh_video": "视频 / YouTube",
        "settings.ngu_canh_game": "游戏",
        "settings.ngu_canh_phim": "影视 / 动漫",
        "settings.ngon_ngu_nghe": "识别语言",
        "settings.ngon_ngu_nghe_auto": "自动识别",
        "settings.ngon_ngu_nghe_en": "英语",
        "settings.ngon_ngu_nghe_ja": "日语",
        "settings.ngon_ngu_nghe_zh": "中文",
        "settings.ngon_ngu_nghe_ko": "韩语",
        "settings.giam_tieng_goc": "配音时压低原声音量",
        "settings.song_ngu": "显示双语字幕（原文 + 译文）",
        "settings.uu_tien_phu_de_mh": "自动识别并翻译屏幕字幕（游戏 / YouTube 最快）",
        "settings.cuon_chieu_mat_moi": "流式分句翻译与人脸/唇动辅助（降低快速说话延迟）",
        "settings.tip_phu_de_mh": "自动扫描屏幕底部已有字幕并即时翻译配音，自动避免与扬声器识别重复播报。",
        "settings.tip_cuon_chieu": "说话同时逐句提交翻译，并结合闭口检测提前断句，显著降低配音延迟。",
        "settings.khoi_ai": "AI 连接",
        "settings.che_do_dich": "翻译模式",
        "settings.nha_cung_cap": "服务商",
        "settings.api_key": "API 密钥",
        "settings.api_key_placeholder": "输入 API Key（仅保存于本地）",
        "settings.hien_key": "显示",
        "settings.an_key": "隐藏",
        "settings.model": "模型",
        "settings.kiem_tra_ai": "测试连接",
        "settings.ai_ok": "AI 连接成功！",
        "settings.ai_loi": "AI 连接失败：{loi}",
        "settings.nang_cao": "高级选项",
        "settings.backend_asr": "语音识别引擎 (ASR)",
        "settings.thiet_bi_loa": "音频设备",
        "settings.thiet_bi_mac_dinh": "系统默认",
        "settings.toc_do_doc": "语速",
        "settings.co_chu_phude": "字幕字号",
        "settings.tu_an_phude": "字幕自动隐藏（秒）",
        "settings.huong_doc": "漫画阅读方向",
        "settings.huong_manga": "日漫（从右到左）",
        "settings.huong_webtoon": "条漫（从上到下）",
        "settings.kieu_chu": "漫画字体",
        "settings.tao_shortcut": "重新创建桌面图标",
        "settings.da_luu": "设置已保存！",
        "settings.xoa_bo_nho_series": "清除漫画上下文记忆",

        # 账号
        "account.tieu_de": "账号中心",
        "account.tab_dang_nhap": "登录",
        "account.tab_dang_ky": "注册",
        "account.ten_hoac_email": "用户名或邮箱",
        "account.ten_dang_nhap": "用户名",
        "account.ten_hien_thi": "显示昵称",
        "account.email": "邮箱（选填）",
        "account.mat_khau": "密码",
        "account.xac_nhan_mat_khau": "确认密码",
        "account.ghi_nho": "记住登录状态",
        "account.nut_dang_nhap": "立即登录",
        "account.nut_dang_ky": "创建账号",
        "account.nut_dung_khach": "以访客身份继续",
        "account.khach_ten": "访客",
        "account.khach_nhan": "访客模式 · 本地",
        "account.thanh_vien_nhan": "AutoTranslator 成员",
        "account.ngay_tham_gia": "加入时间：{ngay}",
        "account.ho_so_tieu_de": "个人资料",
        "account.cap_nhat_ho_so": "保存资料",
        "account.doi_mat_khau": "修改密码",
        "account.mat_khau_cu": "当前密码",
        "account.mat_khau_moi": "新密码",
        "account.dang_xuat": "退出登录",
        "account.mau_avatar": "头像配色",
        "account.thong_ke_tieu_de": "使用统计",
        "account.loi_khong_khop_mk": "两次输入的密码不一致。",
        "account.tb_dang_nhap_ok": "登录成功！",
        "account.tb_dang_ky_ok": "账号创建成功！",
        "account.tb_doi_mk_ok": "密码已修改！",
        "account.tb_luu_ho_so_ok": "资料已更新！",
        "account.tb_dang_xuat": "已退出登录。",

        # 更新
        "update.tieu_de": "软件更新",
        "update.phien_ban_hien_tai": "当前版本",
        "update.nut_kiem_tra": "检查更新",
        "update.dang_kiem_tra": "正在检查新版本...",
        "update.nut_cap_nhat": "立即更新",
        "update.dang_cap_nhat": "正在下载并安装更新...",
        "update.tt_moi_nhat": "当前已是最新版本 ({ver})。",
        "update.tt_co_ban_moi": "发现新版本 {ver}（当前：{cur}）。",
        "update.tt_repo_rieng_tu": "代码仓库为私有，请输入 GitHub Token 以检查更新。",
        "update.tt_khong_co_release": "仓库暂未发布正式版本。",
        "update.tt_loi_mang": "无法连接更新服务器，请检查网络连接。",
        "update.tt_cap_nhat_ok": "更新完成！请重启软件生效。",
        "update.tt_cap_nhat_loi": "更新失败：{loi}",
        "update.token_tuy_chon": "GitHub Token（仅私有仓库需要）",
        "update.token_placeholder": "粘贴 Personal Access Token（不会写入硬盘）",
        "update.lich_su_phien_ban": "更新日志",
        "update.shortcut_tieu_de": "桌面快捷方式",
        "update.shortcut_nut": "创建桌面图标",
        "update.shortcut_ok": "已在桌面创建 AutoTranslator 图标！",
        "update.shortcut_loi": "创建桌面图标失败：{loi}",

        # 系统托盘
        "tray.mo_cua_so": "打开 AutoTranslator",
        "tray.truyen": "漫画翻译 (F8)",
        "tray.phude": "实时音频字幕 (F7)",
        "tray.longtieng": "实时配音",
        "tray.thanh_noi": "显示 / 隐藏悬浮条",
        "tray.thoat": "完全退出",
        "tray.thong_bao_thu_nho": "AutoTranslator 仍在系统托盘中运行。",

        # 错误提示
        "err.thieu_api_key": "未配置 AI API 密钥（仍可使用免费模式）。",
        "err.mang": "网络连接异常，请稍后重试。",
        "err.chung": "发生错误：{loi}",
    },

    "ja": {
        # 共通・ブランド
        "app.ten": "AutoTranslator",
        "app.khau_hieu": "GAME · VIDEO · VOICE",
        "app.mo_ta_ngan": "リアルタイム漫画・字幕・吹き替え翻訳アプリ",
        "app.phien_ban": "バージョン {ver}",
        "chung.bat": "オン",
        "chung.tat": "オフ",
        "chung.dang_chay": "稼働中",
        "chung.san_sang": "準備完了",
        "chung.tam_dung": "一時停止",
        "chung.luu": "保存",
        "chung.huy": "キャンセル",
        "chung.dong": "閉じる",
        "chung.ap_dung": "適用",
        "chung.thu_lai": "再試行",
        "chung.xac_nhan": "確認",
        "chung.thanh_cong": "完了",
        "chung.loi": "エラー",
        "chung.canh_bao": "警告",
        "chung.dang_xu_ly": "処理中...",
        "chung.co": "はい",
        "chung.khong": "いいえ",
        "chung.mo_rong": "展開",
        "chung.thu_gon": "折りたたむ",

        # ナビゲーション
        "nav.trang_chu": "ホーム",
        "nav.cai_dat": "設定",
        "nav.tai_khoan": "アカウント",
        "nav.cap_nhat": "アップデート",
        "nav.thu_nho_tray": "トレイに最小化",
        "nav.mo_thanh_noi": "操作バー",

        # ホーム
        "home.chao_mung": "おかえりなさい、{ten}",
        "home.chao_khach": "画面も音声も、リアルタイムに翻訳準備完了",
        "home.banner_khach": "ログインまたは新規登録すると、プロフィールと利用統計を保存できます。",
        "home.nut_dang_nhap_ngay": "ログイン / 新規登録",
        "home.chip_ai_san_sang": "AI 準備完了",
        "home.chip_ai_mien_phi": "無料モード",
        "home.chip_giong_offline": "オフライン音声 OK",
        "home.chip_giong_thieu": "オフライン音声なし",
        "home.the_truyen_tieu_de": "漫画翻訳",
        "home.the_truyen_mo_ta": "吹き出しを自動検出し、読みやすいレイアウトで自然に翻訳します。",
        "home.the_truyen_nut_bat": "漫画翻訳を開始",
        "home.the_truyen_nut_tat": "漫画翻訳を停止",
        "home.the_truyen_nguon_auto": "自動",
        "home.the_truyen_nguon_cjk": "日 / 韓 / 中",
        "home.the_truyen_nguon_en": "英語",
        "home.the_phude_tieu_de": "動画・ゲーム字幕",
        "home.the_phude_mo_ta": "システム音声をリアルタイム認識し、動画やゲームに字幕を表示します。",
        "home.the_phude_nut_bat": "音声字幕をオン",
        "home.the_phude_nut_tat": "音声字幕をオフ",
        "home.the_phude_link_ocr": "画面文字 OCR 翻訳 (F6)",
        "home.the_phude_nut_ocr_tat": "画面 OCR を停止 (F6)",
        "home.the_longtieng_tieu_de": "リアルタイム吹替",
        "home.the_longtieng_mo_ta": "翻訳音声をリアルタイム再生し、元の音声を自動で抑えて聞きやすくします。",
        "home.the_longtieng_nut_bat": "吹き替えをオン",
        "home.the_longtieng_nut_tat": "吹き替えをオフ",
        "home.thong_ke_truyen": "漫画ページ",
        "home.thong_ke_phude": "字幕フレーズ",
        "home.thong_ke_longtieng": "吹替フレーズ",
        "home.nut_phim_tat": "ショートカット",
        "home.tieu_de_phim_tat": "ショートカット一覧",
        "home.noi_dung_phim_tat": (
            "F8 — 漫画翻訳のオン / オフ\n"
            "F9 — オーバーレイの表示 / 非表示\n"
            "F6 — 動画テキスト OCR のオン / オフ\n"
            "F7 — 音声字幕のオン / オフ\n"
            "Ctrl+Shift+D — リアルタイム吹替のオン / オフ\n"
            "Ctrl+Shift+P — 一時停止 / 再開\n"
            "F10 — 実行中モードを停止"
        ),

        # フローティングバー
        "bar.trang_chu": "ホーム",
        "bar.truyen": "漫画",
        "bar.truyen_dang_bat": "漫画翻訳中",
        "bar.video": "動画",
        "bar.video_dang_bat": "動画翻訳中",
        "bar.phude": "字幕",
        "bar.phude_dang_bat": "字幕オン",
        "bar.longtieng": "吹替",
        "bar.longtieng_dang_bat": "吹替オン",
        "bar.tam_dung": "一時停止",
        "bar.tiep_tuc": "再開",
        "bar.cai_dat": "設定",
        "bar.dong_tat_ca": "停止",
        "bar.tt_san_sang": "待機中",
        "bar.tt_dang_nghe": "聞き取り中...",
        "bar.tt_dang_dich": "翻訳中...",
        "bar.tt_dang_doc": "読み上げ中...",
        "bar.tt_tam_dung": "一時停止中",
        "bar.tt_phu_de_mh": "画面字幕",
        "bar.tt_cuon_chieu": "逐次",
        "bar.tip_trang_chu": "AutoTranslator メイン画面を開く",
        "bar.tip_truyen": "漫画翻訳を切り替え (F8)",
        "bar.tip_video": "動画 OCR 翻訳を切り替え (F6)",
        "bar.tip_phude": "リアルタイム音声字幕を切り替え (F7)",
        "bar.tip_longtieng": "リアルタイム吹替を切り替え (Ctrl+Shift+D)",
        "bar.tip_cai_dat": "クイック設定を開く",
        "bar.tip_thoat": "バーを隠す / モード停止",

        # 設定
        "settings.tieu_de": "アプリ設定",
        "settings.khoi_ngon_ngu": "表示言語",
        "settings.mo_ta_ngon_ngu": "再起動なしでアプリ全体の表示言語を即座に切り替えます。",
        "settings.khoi_giong_noi": "音声・吹き替え",
        "settings.giong_doc": "読み上げ音声",
        "settings.giong_auto": "自動",
        "settings.giong_nu": "女性（南部ベトナム語）",
        "settings.giong_nam": "男性（北部ベトナム語）",
        "settings.giong_nu_ngan": "女性",
        "settings.giong_nam_ngan": "男性",
        "settings.ngu_canh": "コンテンツ種別",
        "settings.ngu_canh_auto": "自動",
        "settings.ngu_canh_video": "動画 / YouTube",
        "settings.ngu_canh_game": "ゲーム",
        "settings.ngu_canh_phim": "映画 / アニメ",
        "settings.ngon_ngu_nghe": "認識言語",
        "settings.ngon_ngu_nghe_auto": "自動検出",
        "settings.ngon_ngu_nghe_en": "英語",
        "settings.ngon_ngu_nghe_ja": "日本語",
        "settings.ngon_ngu_nghe_zh": "中国語",
        "settings.ngon_ngu_nghe_ko": "韓国語",
        "settings.giam_tieng_goc": "吹き替え中に元音量を下げる",
        "settings.song_ngu": "二言語字幕を表示（原文＋訳文）",
        "settings.uu_tien_phu_de_mh": "画面上の字幕を自動認識・翻訳（ゲーム / YouTube 最速）",
        "settings.cuon_chieu_mat_moi": "逐次ストリーミング翻訳＋顔・口元検知（早口動画の遅延低減）",
        "settings.tip_phu_de_mh": "画面下部の字幕をスキャンして即座に翻訳・吹替し、音声認識との重複読み上げを自動防止します。",
        "settings.tip_cuon_chieu": "発話中に節ごとに翻訳を確定し、口閉じ検知と連携して吹替遅延を短縮します。",
        "settings.khoi_ai": "AI 接続",
        "settings.che_do_dich": "翻訳モード",
        "settings.nha_cung_cap": "プロバイダー",
        "settings.api_key": "API キー",
        "settings.api_key_placeholder": "API キーを入力（ローカルのみ保存）",
        "settings.hien_key": "表示",
        "settings.an_key": "隠す",
        "settings.model": "モデル",
        "settings.kiem_tra_ai": "接続テスト",
        "settings.ai_ok": "AI に正常に接続しました！",
        "settings.ai_loi": "AI 接続エラー: {loi}",
        "settings.nang_cao": "詳細設定",
        "settings.backend_asr": "音声認識エンジン (ASR)",
        "settings.thiet_bi_loa": "オーディオ出力先",
        "settings.thiet_bi_mac_dinh": "システム既定",
        "settings.toc_do_doc": "読み上げ速度",
        "settings.co_chu_phude": "字幕フォントサイズ",
        "settings.tu_an_phude": "字幕の自動非表示（秒）",
        "settings.huong_doc": "漫画の読み方向",
        "settings.huong_manga": "マンガ（右 → 左）",
        "settings.huong_webtoon": "ウェブトゥーン（上 → 下）",
        "settings.kieu_chu": "漫画フォント",
        "settings.tao_shortcut": "デスクトップアイコンを再作成",
        "settings.da_luu": "設定を保存しました！",
        "settings.xoa_bo_nho_series": "漫画の文脈メモリを消去",

        # アカウント
        "account.tieu_de": "アカウント",
        "account.tab_dang_nhap": "ログイン",
        "account.tab_dang_ky": "新規登録",
        "account.ten_hoac_email": "ユーザー名またはメール",
        "account.ten_dang_nhap": "ユーザー名",
        "account.ten_hien_thi": "表示名",
        "account.email": "メールアドレス（任意）",
        "account.mat_khau": "パスワード",
        "account.xac_nhan_mat_khau": "パスワード確認",
        "account.ghi_nho": "ログイン状態を保持",
        "account.nut_dang_nhap": "ログイン",
        "account.nut_dang_ky": "アカウント作成",
        "account.nut_dung_khach": "ゲストとして続ける",
        "account.khach_ten": "ゲスト",
        "account.khach_nhan": "ゲストモード・ローカル",
        "account.thanh_vien_nhan": "AutoTranslator メンバー",
        "account.ngay_tham_gia": "登録日: {ngay}",
        "account.ho_so_tieu_de": "プロフィール",
        "account.cap_nhat_ho_so": "プロフィール保存",
        "account.doi_mat_khau": "パスワード変更",
        "account.mat_khau_cu": "現在のパスワード",
        "account.mat_khau_moi": "新しいパスワード",
        "account.dang_xuat": "ログアウト",
        "account.mau_avatar": "アバターカラー",
        "account.thong_ke_tieu_de": "利用統計",
        "account.loi_khong_khop_mk": "確認用パスワードが一致しません。",
        "account.tb_dang_nhap_ok": "ログインしました！",
        "account.tb_dang_ky_ok": "アカウントを作成しました！",
        "account.tb_doi_mk_ok": "パスワードを変更しました！",
        "account.tb_luu_ho_so_ok": "プロフィールを更新しました！",
        "account.tb_dang_xuat": "ログアウトしました。",

        # アップデート
        "update.tieu_de": "ソフトウェア更新",
        "update.phien_ban_hien_tai": "現在のバージョン",
        "update.nut_kiem_tra": "更新を確認",
        "update.dang_kiem_tra": "最新リリースを確認中...",
        "update.nut_cap_nhat": "今すぐ更新",
        "update.dang_cap_nhat": "アップデートをダウンロードして適用中...",
        "update.tt_moi_nhat": "最新バージョン ({ver}) を使用中です。",
        "update.tt_co_ban_moi": "新しいバージョン {ver} が利用可能です（現在: {cur}）。",
        "update.tt_repo_rieng_tu": "非公開リポジトリです。確認するには GitHub Token を入力してください。",
        "update.tt_khong_co_release": "まだ公式リリースが公開されていません。",
        "update.tt_loi_mang": "更新サーバーに接続できません。ネットワークを確認してください。",
        "update.tt_cap_nhat_ok": "更新が完了しました！アプリを再起動してください。",
        "update.tt_cap_nhat_loi": "更新に失敗しました: {loi}",
        "update.token_tuy_chon": "GitHub Token（非公開リポジトリのみ必要）",
        "update.token_placeholder": "Personal Access Token を貼り付け（保存されません）",
        "update.lich_su_phien_ban": "リリース履歴",
        "update.shortcut_tieu_de": "デスクトップショートカット",
        "update.shortcut_nut": "デスクトップアイコンを作成",
        "update.shortcut_ok": "デスクトップに AutoTranslator アイコンを作成しました！",
        "update.shortcut_loi": "アイコン作成に失敗しました: {loi}",

        # システムトレイ
        "tray.mo_cua_so": "AutoTranslator を開く",
        "tray.truyen": "漫画翻訳 (F8)",
        "tray.phude": "リアルタイム音声字幕 (F7)",
        "tray.longtieng": "リアルタイム吹替",
        "tray.thanh_noi": "操作バーの表示 / 非表示",
        "tray.thoat": "終了",
        "tray.thong_bao_thu_nho": "AutoTranslator はシステムトレイで動作を続けています。",

        # エラー・通知
        "err.thieu_api_key": "AI API キーが未設定です（無料モードはそのまま利用できます）。",
        "err.mang": "ネットワークエラーが発生しました。再試行してください。",
        "err.chung": "エラーが発生しました: {loi}",
    },
}

_khoa_trang_thai = threading.RLock()
_ngon_ngu_hien_tai = NGON_NGU_MAC_DINH
_danh_sach_lang_nghe = []


def _chuan_hoa_ma(ma: str) -> str:
    """Chuẩn hóa mã ngôn ngữ (hỗ trợ cả dạng 'vi-VN', 'ja_JP' -> 'vi', 'ja')."""
    s = str(ma or "").strip().lower()
    if s in TU_DIEN:
        return s
    goc = s.replace("_", "-").split("-")[0]
    if goc in TU_DIEN:
        return goc
    return NGON_NGU_MAC_DINH


def _doc_ngon_ngu_tu_dia(duong_dan: str | None = None) -> str:
    """Đọc khóa 'ngon_ngu_ui' từ cau_hinh_ai.json mà không đụng tới các khóa khác."""
    path = duong_dan or _FILE_CAU_HINH
    if not os.path.isfile(path):
        return NGON_NGU_MAC_DINH
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict) and data.get("ngon_ngu_ui"):
            return _chuan_hoa_ma(data["ngon_ngu_ui"])
    except Exception:
        pass
    return NGON_NGU_MAC_DINH


def _luu_ngon_ngu_nguyen_tu(ma: str, duong_dan: str | None = None) -> bool:
    """
    Ghi khóa 'ngon_ngu_ui' vào cau_hinh_ai.json theo cách nguyên tử (tmp + os.replace),
    luôn đọc dữ liệu hiện tại trước để bảo toàn 100% api_key và mọi thiết lập khác.
    """
    path = duong_dan or _FILE_CAU_HINH
    du_lieu = {}
    if os.path.isfile(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                raw = json.load(f)
            if isinstance(raw, dict):
                du_lieu = raw
        except Exception:
            # Nếu file cũ bị hỏng JSON, không ghi đè mất dấu vết
            return False

    du_lieu["ngon_ngu_ui"] = ma
    tmp_path = f"{path}.i18n.{os.getpid()}.tmp"
    try:
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(du_lieu, f, ensure_ascii=False, indent=2)
        os.replace(tmp_path, path)
        return True
    except Exception:
        try:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
        except Exception:
            pass
        return False


def lay_ngon_ngu() -> str:
    """Trả về mã ngôn ngữ giao diện đang áp dụng ('vi' | 'en' | 'zh' | 'ja')."""
    with _khoa_trang_thai:
        return _ngon_ngu_hien_tai


def lay_font_uu_tien(ma: str | None = None) -> list[str]:
    """Trả về danh sách font ưu tiên cho ngôn ngữ hiện tại hoặc mã chỉ định."""
    code = _chuan_hoa_ma(ma) if ma else lay_ngon_ngu()
    return list(FONT_THEO_NGON_NGU.get(code, FONT_THEO_NGON_NGU["vi"]))


def dang_ky_lang_nghe(cb) -> None:
    """Đăng ký callback nhận thông báo ngay khi đổi ngôn ngữ: cb(ma_ngon_ngu) hoặc cb()."""
    if not callable(cb):
        return
    with _khoa_trang_thai:
        if cb not in _danh_sach_lang_nghe:
            _danh_sach_lang_nghe.append(cb)


def huy_dang_ky_lang_nghe(cb) -> None:
    """Gỡ callback lắng nghe đổi ngôn ngữ (an toàn khi cửa sổ con đóng lại)."""
    with _khoa_trang_thai:
        try:
            _danh_sach_lang_nghe.remove(cb)
        except ValueError:
            pass


def _goi_callback(cb, ma: str) -> None:
    """Gọi callback hỗ trợ cả dạng 1 tham số cb(ma) lẫn 0 tham số cb()."""
    try:
        sig = inspect.signature(cb)
        params = [
            p for p in sig.parameters.values()
            if p.kind in (inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD)
        ]
        has_var = any(p.kind == inspect.Parameter.VAR_POSITIONAL for p in sig.parameters.values())
        if has_var or len(params) >= 1:
            cb(ma)
        else:
            cb()
    except TypeError:
        try:
            cb()
        except Exception:
            pass
    except Exception:
        pass


def dat_ngon_ngu(ma: str, luu: bool = True, duong_dan_cau_hinh: str | None = None) -> str:
    """
    Chuyển ngôn ngữ giao diện ngay lập tức:
    - Lưu nguyên tử vào cau_hinh_ai.json dưới khóa 'ngon_ngu_ui' (nếu luu=True).
    - Gọi toàn bộ listener đã đăng ký để UI cập nhật chữ tức thì không cần khởi động lại.
    """
    global _ngon_ngu_hien_tai
    ma_chuan = _chuan_hoa_ma(ma)
    with _khoa_trang_thai:
        _ngon_ngu_hien_tai = ma_chuan
        callbacks = list(_danh_sach_lang_nghe)

    if luu:
        _luu_ngon_ngu_nguyen_tu(ma_chuan, duong_dan=duong_dan_cau_hinh)

    for cb in callbacks:
        _goi_callback(cb, ma_chuan)

    return ma_chuan


def t(khoa: str, **kwargs) -> str:
    """
    Tra chuỗi giao diện theo khóa ở ngôn ngữ hiện tại.
    Tự dự phòng về Tiếng Việt -> Tiếng Anh -> tên khóa gốc để không bao giờ crash UI.
    """
    code = lay_ngon_ngu()
    mau = (
        TU_DIEN.get(code, {}).get(khoa)
        or TU_DIEN["vi"].get(khoa)
        or TU_DIEN["en"].get(khoa)
        or khoa
    )
    if kwargs:
        try:
            return mau.format(**kwargs)
        except Exception:
            return mau
    return mau


def lay_tat_ca_khoa() -> set[str]:
    """Trả về tập hợp toàn bộ khóa dịch chuẩn."""
    return set(TU_DIEN["vi"].keys())


def kiem_tra_du_ban_dich() -> dict[str, list[str]]:
    """Kiểm tra khóa thiếu ở từng ngôn ngữ; giá trị rỗng ở cả 4 mã nghĩa là đạt 100%."""
    chuan = lay_tat_ca_khoa()
    ket_qua = {}
    for ma, _ in NGON_NGU_HO_TRO:
        khoa_co = set(TU_DIEN.get(ma, {}).keys())
        ket_qua[ma] = sorted(chuan - khoa_co)
    return ket_qua


# Khởi tạo ngôn ngữ từ cau_hinh_ai.json khi import module
_ngon_ngu_hien_tai = _doc_ngon_ngu_tu_dia()
