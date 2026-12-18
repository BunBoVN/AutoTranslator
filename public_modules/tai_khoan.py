# -*- coding: utf-8 -*-
"""
Hệ thống quản lý tài khoản cục bộ cho ứng dụng desktop AutoTranslator.
- Lưu trữ SQLite tại %LOCALAPPDATA%\\AutoTranslator\\nguoi_dung.db (tạo thư mục tự động).
- TUYỆT ĐỐI KHÔNG lưu api_key hay token nhạy cảm vào cơ sở dữ liệu tài khoản.
- Mật khẩu được băm bằng PBKDF2-HMAC-SHA256 (salt ngẫu nhiên 16 byte, 200.000 vòng)
  và so khớp hằng thời gian (hmac.compare_digest).
- Hỗ trợ chế độ Khách dùng ngay không cản trở, ghi nhớ phiên đăng nhập, đổi mật khẩu,
  cập nhật hồ sơ và thống kê sử dụng (truyện tranh / phụ đề / lồng tiếng).
"""

import contextlib
import hashlib
import hmac
import os
import re
import secrets
import sqlite3
import tempfile
import threading
from datetime import datetime, timezone

PBKDF2_ITERATIONS = 200_000
SALT_BYTES = 16

# Bảng màu avatar hài hòa phong cách Vice City Dusk
MAU_AVATAR_GOI_Y = (
    "#FF4D8D",  # Vice Coral
    "#1BD5FF",  # Ocean Cyan
    "#FF9E44",  # Sunset Amber
    "#8B5CF6",  # Leonida Violet
    "#10B981",  # Palm Emerald
    "#F43F5E",  # Neon Rose
)

_RE_TEN_DANG_NHAP = re.compile(r"^[A-Za-z0-9_.-]{3,32}$")
_RE_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_RE_MAU_HEX = re.compile(r"^#[0-9A-Fa-f]{6}$")

_LOAI_THONG_KE_MAP = {
    "truyen": "so_trang_truyen",
    "manga": "so_trang_truyen",
    "trang_truyen": "so_trang_truyen",
    "phu_de": "so_cau_phu_de",
    "phude": "so_cau_phu_de",
    "subtitle": "so_cau_phu_de",
    "long_tieng": "so_cau_long_tieng",
    "longtieng": "so_cau_long_tieng",
    "dubbing": "so_cau_long_tieng",
}


def lay_duong_dan_db_mac_dinh() -> str:
    """Trả về đường dẫn SQLite mặc định trong %LOCALAPPDATA%\\AutoTranslator\\nguoi_dung.db."""
    goc = os.environ.get("LOCALAPPDATA") or tempfile.gettempdir()
    thu_muc = os.path.join(goc, "AutoTranslator")
    return os.path.join(thu_muc, "nguoi_dung.db")


def _gio_utc_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def _tao_chu_cai_avatar(ten: str) -> str:
    """Lấy 1-2 chữ cái đại diện gọn đẹp cho avatar."""
    parts = [p for p in str(ten or "").strip().split() if p]
    if not parts:
        return "AT"
    if len(parts) == 1:
        return parts[0][:2].upper()
    return (parts[0][0] + parts[-1][0]).upper()


def bam_mat_khau(mat_khau: str) -> str:
    """Băm mật khẩu bằng PBKDF2-HMAC-SHA256 với salt 16 byte và 200.000 vòng."""
    salt = secrets.token_bytes(SALT_BYTES)
    dk = hashlib.pbkdf2_hmac(
        "sha256",
        mat_khau.encode("utf-8"),
        salt,
        PBKDF2_ITERATIONS,
    )
    return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${salt.hex()}${dk.hex()}"


def kiem_tra_mat_khau(mat_khau: str, chuoi_bam: str) -> bool:
    """Kiểm tra mật khẩu khớp với chuỗi băm PBKDF2 bằng so khớp hằng thời gian."""
    try:
        loai, vong_str, salt_hex, hash_hex = str(chuoi_bam or "").split("$", 3)
        if loai != "pbkdf2_sha256":
            return False
        so_vong = int(vong_str)
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(hash_hex)
        actual = hashlib.pbkdf2_hmac("sha256", mat_khau.encode("utf-8"), salt, so_vong)
        return hmac.compare_digest(actual, expected)
    except Exception:
        return False


def _kiem_tra_hop_le_mat_khau(mat_khau: str) -> tuple[bool, str, str]:
    """Kiểm tra độ mạnh cơ bản của mật khẩu."""
    if not isinstance(mat_khau, str) or len(mat_khau) < 6:
        return False, "mat_khau_ngan", "Mật khẩu phải có ít nhất 6 ký tự."
    if len(mat_khau) > 128:
        return False, "mat_khau_dai", "Mật khẩu không được vượt quá 128 ký tự."
    if not mat_khau.strip():
        return False, "mat_khau_rong", "Mật khẩu không được chỉ chứa khoảng trắng."
    if len(set(mat_khau)) < 2:
        return False, "mat_khau_yeu", "Mật khẩu quá đơn giản, vui lòng dùng ít nhất 2 ký tự khác nhau."
    return True, "", ""


class QuanLyTaiKhoan:
    """Quản lý đăng ký, đăng nhập, phiên ghi nhớ, hồ sơ và thống kê tài khoản."""

    def __init__(self, duong_dan_db: str | None = None):
        self._duong_dan_tuy_chon = bool(duong_dan_db)
        self.duong_dan_db = duong_dan_db or lay_duong_dan_db_mac_dinh()
        self._khoa = threading.RLock()
        self._ho_so_hien_tai: dict | None = None
        self._thong_ke_khach = {"truyen": 0, "phu_de": 0, "long_tieng": 0}
        try:
            self._khoi_tao_db()
        except (OSError, sqlite3.Error):
            if self._duong_dan_tuy_chon:
                raise
            # Dự phòng sang thư mục tạm nếu %LOCALAPPDATA% bị hạn chế quyền ghi
            self.duong_dan_db = os.path.join(tempfile.gettempdir(), "AutoTranslator", "nguoi_dung.db")
            self._khoi_tao_db()

    @contextlib.contextmanager
    def _ket_noi(self):
        thu_muc = os.path.dirname(os.path.abspath(self.duong_dan_db))
        os.makedirs(thu_muc, exist_ok=True)
        conn = sqlite3.connect(self.duong_dan_db, timeout=10)
        conn.row_factory = sqlite3.Row
        try:
            with conn:
                yield conn
        finally:
            conn.close()

    def _khoi_tao_db(self) -> None:
        with self._khoa:
            with self._ket_noi() as conn:
                conn.executescript(
                    """
                    CREATE TABLE IF NOT EXISTS nguoi_dung (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        ten_dang_nhap TEXT NOT NULL,
                        ten_dang_nhap_lower TEXT NOT NULL UNIQUE,
                        ten_hien_thi TEXT NOT NULL,
                        email TEXT NOT NULL DEFAULT '',
                        email_lower TEXT NOT NULL DEFAULT '',
                        mat_khau_hash TEXT NOT NULL,
                        mau_avatar TEXT NOT NULL DEFAULT '#FF4D8D',
                        so_trang_truyen INTEGER NOT NULL DEFAULT 0,
                        so_cau_phu_de INTEGER NOT NULL DEFAULT 0,
                        so_cau_long_tieng INTEGER NOT NULL DEFAULT 0,
                        ngay_tao TEXT NOT NULL,
                        lan_dang_nhap_cuoi TEXT NOT NULL DEFAULT ''
                    );

                    CREATE TABLE IF NOT EXISTS phien_dang_nhap (
                        id INTEGER PRIMARY KEY CHECK (id = 1),
                        nguoi_dung_id INTEGER,
                        la_khach INTEGER NOT NULL DEFAULT 0,
                        ghi_nho INTEGER NOT NULL DEFAULT 0,
                        cap_nhat_luc TEXT NOT NULL
                    );
                    """
                )
                conn.commit()

    @staticmethod
    def _dong_thanh_ho_so(row: sqlite3.Row, ghi_nho: bool = True) -> dict:
        """Chuyển dòng SQLite thành dict hồ sơ sạch (KHÔNG bao gồm mat_khau_hash)."""
        ten_ht = row["ten_hien_thi"] or row["ten_dang_nhap"]
        return {
            "id": int(row["id"]),
            "la_khach": False,
            "ten_dang_nhap": str(row["ten_dang_nhap"]),
            "ten_hien_thi": str(ten_ht),
            "email": str(row["email"] or ""),
            "mau_avatar": str(row["mau_avatar"] or MAU_AVATAR_GOI_Y[0]),
            "chu_cai_avatar": _tao_chu_cai_avatar(ten_ht),
            "ngay_tao": str(row["ngay_tao"] or ""),
            "lan_dang_nhap_cuoi": str(row["lan_dang_nhap_cuoi"] or ""),
            "ghi_nho": bool(ghi_nho),
            "thong_ke": {
                "truyen": int(row["so_trang_truyen"] or 0),
                "phu_de": int(row["so_cau_phu_de"] or 0),
                "long_tieng": int(row["so_cau_long_tieng"] or 0),
            },
        }

    def _tao_ho_so_khach(self) -> dict:
        return {
            "id": None,
            "la_khach": True,
            "ten_dang_nhap": "khach",
            "ten_hien_thi": "Khách",
            "email": "",
            "mau_avatar": "#1BD5FF",
            "chu_cai_avatar": "AT",
            "ngay_tao": "",
            "lan_dang_nhap_cuoi": "",
            "ghi_nho": False,
            "thong_ke": dict(self._thong_ke_khach),
        }

    def _luu_phien(self, conn: sqlite3.Connection, nguoi_dung_id: int | None, la_khach: bool, ghi_nho: bool) -> None:
        conn.execute(
            """
            INSERT INTO phien_dang_nhap (id, nguoi_dung_id, la_khach, ghi_nho, cap_nhat_luc)
            VALUES (1, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                nguoi_dung_id = excluded.nguoi_dung_id,
                la_khach = excluded.la_khach,
                ghi_nho = excluded.ghi_nho,
                cap_nhat_luc = excluded.cap_nhat_luc
            """,
            (nguoi_dung_id, 1 if la_khach else 0, 1 if ghi_nho else 0, _gio_utc_iso()),
        )

    def dang_ky(
        self,
        ten_dang_nhap: str,
        ten_hien_thi: str,
        email: str = "",
        mat_khau: str = "",
        tu_dang_nhap: bool = True,
        ghi_nho: bool = True,
    ) -> dict:
        """Đăng ký tài khoản mới với kiểm tra dữ liệu đầy đủ và băm PBKDF2."""
        user = str(ten_dang_nhap or "").strip()
        hien_thi = str(ten_hien_thi or "").strip() or user
        mail = str(email or "").strip()

        if not _RE_TEN_DANG_NHAP.match(user):
            return {
                "ok": False,
                "ma_loi": "ten_dang_nhap_khong_hop_le",
                "thong_bao": "Tên đăng nhập phải dài 3-32 ký tự và chỉ gồm chữ, số, '_', '.', '-'.",
                "ho_so": None,
            }
        if len(hien_thi) > 50:
            return {
                "ok": False,
                "ma_loi": "ten_hien_thi_dai",
                "thong_bao": "Tên hiển thị tối đa 50 ký tự.",
                "ho_so": None,
            }
        if mail and not _RE_EMAIL.match(mail):
            return {
                "ok": False,
                "ma_loi": "email_khong_hop_le",
                "thong_bao": "Địa chỉ email không đúng định dạng.",
                "ho_so": None,
            }
        mk_ok, ma_mk, tb_mk = _kiem_tra_hop_le_mat_khau(mat_khau)
        if not mk_ok:
            return {"ok": False, "ma_loi": ma_mk, "thong_bao": tb_mk, "ho_so": None}

        user_low = user.lower()
        mail_low = mail.lower()
        mau = MAU_AVATAR_GOI_Y[sum(ord(c) for c in user_low) % len(MAU_AVATAR_GOI_Y)]
        now = _gio_utc_iso()
        mk_hash = bam_mat_khau(mat_khau)

        with self._khoa:
            try:
                with self._ket_noi() as conn:
                    cur = conn.execute(
                        "SELECT id FROM nguoi_dung WHERE ten_dang_nhap_lower = ?",
                        (user_low,),
                    )
                    if cur.fetchone():
                        return {
                            "ok": False,
                            "ma_loi": "trung_ten_dang_nhap",
                            "thong_bao": "Tên đăng nhập này đã tồn tại.",
                            "ho_so": None,
                        }
                    if mail_low:
                        cur_m = conn.execute(
                            "SELECT id FROM nguoi_dung WHERE email_lower = ?",
                            (mail_low,),
                        )
                        if cur_m.fetchone():
                            return {
                                "ok": False,
                                "ma_loi": "trung_email",
                                "thong_bao": "Email này đã được sử dụng cho tài khoản khác.",
                                "ho_so": None,
                            }

                    cur_ins = conn.execute(
                        """
                        INSERT INTO nguoi_dung (
                            ten_dang_nhap, ten_dang_nhap_lower, ten_hien_thi,
                            email, email_lower, mat_khau_hash, mau_avatar,
                            ngay_tao, lan_dang_nhap_cuoi
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (user, user_low, hien_thi, mail, mail_low, mk_hash, mau, now, now if tu_dang_nhap else ""),
                    )
                    uid = int(cur_ins.lastrowid)
                    row = conn.execute("SELECT * FROM nguoi_dung WHERE id = ?", (uid,)).fetchone()
                    ho_so = self._dong_thanh_ho_so(row, ghi_nho=ghi_nho)
                    if tu_dang_nhap:
                        self._luu_phien(conn, uid if ghi_nho else None, la_khach=False, ghi_nho=ghi_nho)
                        self._ho_so_hien_tai = ho_so
                    conn.commit()
                    return {
                        "ok": True,
                        "ma_loi": "",
                        "thong_bao": "Tạo tài khoản thành công!",
                        "ho_so": dict(ho_so),
                    }
            except sqlite3.IntegrityError:
                return {
                    "ok": False,
                    "ma_loi": "trung_du_lieu",
                    "thong_bao": "Tên đăng nhập hoặc email đã tồn tại.",
                    "ho_so": None,
                }
            except Exception as e:
                return {
                    "ok": False,
                    "ma_loi": "loi_db",
                    "thong_bao": f"Không thể tạo tài khoản: {e}",
                    "ho_so": None,
                }

    def dang_nhap(self, ten_hoac_email: str, mat_khau: str, ghi_nho: bool = True) -> dict:
        """Đăng nhập bằng tên đăng nhập hoặc email."""
        dinh_danh = str(ten_hoac_email or "").strip().lower()
        if not dinh_danh or not mat_khau:
            return {
                "ok": False,
                "ma_loi": "thieu_thong_tin",
                "thong_bao": "Vui lòng nhập đầy đủ tài khoản và mật khẩu.",
                "ho_so": None,
            }

        with self._khoa:
            with self._ket_noi() as conn:
                row = conn.execute(
                    """
                    SELECT * FROM nguoi_dung
                    WHERE ten_dang_nhap_lower = ? OR (email_lower != '' AND email_lower = ?)
                    LIMIT 1
                    """,
                    (dinh_danh, dinh_danh),
                ).fetchone()

                if not row or not kiem_tra_mat_khau(mat_khau, row["mat_khau_hash"]):
                    return {
                        "ok": False,
                        "ma_loi": "sai_thong_tin",
                        "thong_bao": "Tên đăng nhập/email hoặc mật khẩu không đúng.",
                        "ho_so": None,
                    }

                now = _gio_utc_iso()
                conn.execute(
                    "UPDATE nguoi_dung SET lan_dang_nhap_cuoi = ? WHERE id = ?",
                    (now, row["id"]),
                )
                self._luu_phien(
                    conn,
                    int(row["id"]) if ghi_nho else None,
                    la_khach=False,
                    ghi_nho=bool(ghi_nho),
                )
                row_moi = conn.execute("SELECT * FROM nguoi_dung WHERE id = ?", (row["id"],)).fetchone()
                conn.commit()
                ho_so = self._dong_thanh_ho_so(row_moi, ghi_nho=bool(ghi_nho))
                self._ho_so_hien_tai = ho_so
                return {
                    "ok": True,
                    "ma_loi": "",
                    "thong_bao": "Đăng nhập thành công!",
                    "ho_so": dict(ho_so),
                }

    def dang_nhap_khach(self) -> dict:
        """Vào thẳng ứng dụng ở chế độ Khách không cần tạo tài khoản."""
        with self._khoa:
            with self._ket_noi() as conn:
                self._luu_phien(conn, None, la_khach=True, ghi_nho=False)
                conn.commit()
            ho_so = self._tao_ho_so_khach()
            self._ho_so_hien_tai = ho_so
            return {
                "ok": True,
                "ma_loi": "",
                "thong_bao": "Đang sử dụng chế độ Khách.",
                "ho_so": dict(ho_so),
            }

    def khoi_phuc_phien(self) -> dict | None:
        """Tự động khôi phục phiên đã tick Ghi nhớ trước đó; trả None nếu không có."""
        with self._khoa:
            with self._ket_noi() as conn:
                phien = conn.execute("SELECT * FROM phien_dang_nhap WHERE id = 1").fetchone()
                if not phien or not phien["ghi_nho"] or not phien["nguoi_dung_id"]:
                    return None
                row = conn.execute(
                    "SELECT * FROM nguoi_dung WHERE id = ?",
                    (phien["nguoi_dung_id"],),
                ).fetchone()
                if not row:
                    return None
                ho_so = self._dong_thanh_ho_so(row, ghi_nho=True)
                self._ho_so_hien_tai = ho_so
                return dict(ho_so)

    def dang_xuat(self) -> dict:
        """Đăng xuất khỏi tài khoản hiện tại và xóa phiên ghi nhớ."""
        with self._khoa:
            with self._ket_noi() as conn:
                self._luu_phien(conn, None, la_khach=False, ghi_nho=False)
                conn.commit()
            self._ho_so_hien_tai = None
            return {
                "ok": True,
                "ma_loi": "",
                "thong_bao": "Đã đăng xuất.",
                "ho_so": None,
            }

    def doi_mat_khau(self, mat_khau_cu: str, mat_khau_moi: str) -> dict:
        """Đổi mật khẩu cho tài khoản đang đăng nhập (không áp dụng cho Khách)."""
        with self._khoa:
            if not self._ho_so_hien_tai or self._ho_so_hien_tai.get("la_khach"):
                return {
                    "ok": False,
                    "ma_loi": "chua_dang_nhap",
                    "thong_bao": "Vui lòng đăng nhập tài khoản trước khi đổi mật khẩu.",
                    "ho_so": None,
                }
            mk_ok, ma_mk, tb_mk = _kiem_tra_hop_le_mat_khau(mat_khau_moi)
            if not mk_ok:
                return {"ok": False, "ma_loi": ma_mk, "thong_bao": tb_mk, "ho_so": None}

            uid = self._ho_so_hien_tai["id"]
            with self._ket_noi() as conn:
                row = conn.execute("SELECT mat_khau_hash FROM nguoi_dung WHERE id = ?", (uid,)).fetchone()
                if not row or not kiem_tra_mat_khau(str(mat_khau_cu or ""), row["mat_khau_hash"]):
                    return {
                        "ok": False,
                        "ma_loi": "sai_mat_khau_cu",
                        "thong_bao": "Mật khẩu hiện tại không đúng.",
                        "ho_so": None,
                    }
                moi_hash = bam_mat_khau(mat_khau_moi)
                conn.execute(
                    "UPDATE nguoi_dung SET mat_khau_hash = ? WHERE id = ?",
                    (moi_hash, uid),
                )
                conn.commit()
            return {
                "ok": True,
                "ma_loi": "",
                "thong_bao": "Đổi mật khẩu thành công!",
                "ho_so": self.lay_ho_so_hien_tai(),
            }

    def cap_nhat_ho_so(
        self,
        ten_hien_thi: str | None = None,
        email: str | None = None,
        mau_avatar: str | None = None,
    ) -> dict:
        """Cập nhật tên hiển thị, email và màu avatar cho tài khoản hiện tại."""
        with self._khoa:
            if not self._ho_so_hien_tai or self._ho_so_hien_tai.get("la_khach"):
                return {
                    "ok": False,
                    "ma_loi": "chua_dang_nhap",
                    "thong_bao": "Chế độ Khách không thể lưu hồ sơ. Hãy đăng ký hoặc đăng nhập.",
                    "ho_so": None,
                }

            uid = self._ho_so_hien_tai["id"]
            ten_moi = (
                str(ten_hien_thi).strip()
                if ten_hien_thi is not None
                else self._ho_so_hien_tai["ten_hien_thi"]
            )
            if not ten_moi or len(ten_moi) > 50:
                return {
                    "ok": False,
                    "ma_loi": "ten_hien_thi_khong_hop_le",
                    "thong_bao": "Tên hiển thị phải từ 1 đến 50 ký tự.",
                    "ho_so": None,
                }

            mail_moi = (
                str(email).strip()
                if email is not None
                else self._ho_so_hien_tai["email"]
            )
            if mail_moi and not _RE_EMAIL.match(mail_moi):
                return {
                    "ok": False,
                    "ma_loi": "email_khong_hop_le",
                    "thong_bao": "Địa chỉ email không hợp lệ.",
                    "ho_so": None,
                }

            mau_moi = (
                str(mau_avatar).strip()
                if mau_avatar is not None
                else self._ho_so_hien_tai["mau_avatar"]
            )
            if not _RE_MAU_HEX.match(mau_moi):
                mau_moi = self._ho_so_hien_tai["mau_avatar"]

            mail_low = mail_moi.lower()
            with self._ket_noi() as conn:
                if mail_low:
                    trung = conn.execute(
                        "SELECT id FROM nguoi_dung WHERE email_lower = ? AND id != ?",
                        (mail_low, uid),
                    ).fetchone()
                    if trung:
                        return {
                            "ok": False,
                            "ma_loi": "trung_email",
                            "thong_bao": "Email này đã thuộc về tài khoản khác.",
                            "ho_so": None,
                        }
                conn.execute(
                    """
                    UPDATE nguoi_dung
                    SET ten_hien_thi = ?, email = ?, email_lower = ?, mau_avatar = ?
                    WHERE id = ?
                    """,
                    (ten_moi, mail_moi, mail_low, mau_moi, uid),
                )
                row = conn.execute("SELECT * FROM nguoi_dung WHERE id = ?", (uid,)).fetchone()
                conn.commit()

            ghi_nho = bool(self._ho_so_hien_tai.get("ghi_nho", True))
            self._ho_so_hien_tai = self._dong_thanh_ho_so(row, ghi_nho=ghi_nho)
            return {
                "ok": True,
                "ma_loi": "",
                "thong_bao": "Đã cập nhật hồ sơ!",
                "ho_so": self.lay_ho_so_hien_tai(),
            }

    def ghi_nhan_thong_ke(self, loai: str, so_luong: int = 1) -> dict:
        """
        Cộng dồn thống kê sử dụng theo tài khoản hiện tại.
        loai: 'truyen' | 'phu_de' | 'long_tieng' (chấp nhận cả 'manga'/'subtitle'/'dubbing').
        """
        so = max(0, int(so_luong or 0))
        khoa_cot = _LOAI_THONG_KE_MAP.get(str(loai or "").strip().lower())
        if not khoa_cot or so == 0:
            return {"ok": False, "thong_ke": self._lay_thong_ke_hien_tai()}

        khoa_ngan = (
            "truyen" if khoa_cot == "so_trang_truyen"
            else "phu_de" if khoa_cot == "so_cau_phu_de"
            else "long_tieng"
        )
        with self._khoa:
            if not self._ho_so_hien_tai or self._ho_so_hien_tai.get("la_khach"):
                self._thong_ke_khach[khoa_ngan] += so
                if self._ho_so_hien_tai and self._ho_so_hien_tai.get("la_khach"):
                    self._ho_so_hien_tai["thong_ke"] = dict(self._thong_ke_khach)
                return {"ok": True, "thong_ke": dict(self._thong_ke_khach)}

            uid = self._ho_so_hien_tai["id"]
            with self._ket_noi() as conn:
                conn.execute(
                    f"UPDATE nguoi_dung SET {khoa_cot} = {khoa_cot} + ? WHERE id = ?",
                    (so, uid),
                )
                row = conn.execute("SELECT * FROM nguoi_dung WHERE id = ?", (uid,)).fetchone()
                conn.commit()

            ghi_nho = bool(self._ho_so_hien_tai.get("ghi_nho", True))
            self._ho_so_hien_tai = self._dong_thanh_ho_so(row, ghi_nho=ghi_nho)
            return {"ok": True, "thong_ke": dict(self._ho_so_hien_tai["thong_ke"])}

    def _lay_thong_ke_hien_tai(self) -> dict:
        if self._ho_so_hien_tai:
            return dict(self._ho_so_hien_tai.get("thong_ke", {}))
        return dict(self._thong_ke_khach)

    def lay_ho_so_hien_tai(self) -> dict | None:
        """Trả về bản sao hồ sơ hiện tại (hoặc None nếu chưa đăng nhập / chưa vào chế độ Khách)."""
        with self._khoa:
            if self._ho_so_hien_tai is None:
                return None
            ban_sao = dict(self._ho_so_hien_tai)
            ban_sao["thong_ke"] = dict(self._ho_so_hien_tai.get("thong_ke", {}))
            return ban_sao


_QUAN_LY_MAC_DINH: QuanLyTaiKhoan | None = None
_KHOA_SINGLETON = threading.Lock()


def lay_quan_ly_tai_khoan() -> QuanLyTaiKhoan:
    """Lấy thể hiện QuanLyTaiKhoan dùng chung trong toàn ứng dụng."""
    global _QUAN_LY_MAC_DINH
    with _KHOA_SINGLETON:
        if _QUAN_LY_MAC_DINH is None:
            _QUAN_LY_MAC_DINH = QuanLyTaiKhoan()
        return _QUAN_LY_MAC_DINH
