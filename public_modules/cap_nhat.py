# -*- coding: utf-8 -*-
"""
Hệ thống kiểm tra và cập nhật phiên bản cho AutoTranslator.
- Kiểm tra GitHub Releases API (hỗ trợ header token tùy chọn cho repo riêng tư)
  hoặc file manifest JSON tùy chỉnh.
- Phân loại trạng thái rõ ràng:
  'co_ban_moi' | 'moi_nhat' | 'repo_rieng_tu' | 'khong_co_release' | 'loi_mang'.
- Cập nhật an toàn qua git pull --ff-only (khi kho sạch) hoặc tải gói .zip release
  kèm kiểm tra SHA-256 (nếu có), sao lưu trước khi ghi đè và tuyệt đối bảo toàn
  cau_hinh_ai.json / venv / models.
"""

import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import zipfile
from datetime import datetime, timezone

import requests

PHIEN_BAN_HIEN_TAI = "2.0.0"
REPO_MAC_DINH = "BunBoVN/AutoTranslator"

LICH_SU_PHIEN_BAN = [
    {
        "phien_ban": "2.0.0",
        "ngay": "2026-12-16",
        "tieu_de": "Ứng dụng Desktop hoàn chỉnh & Phong cách Vice City Dusk",
        "thay_doi": [
            "Giao diện desktop hiện đại lấy cảm hứng Vice City Dusk, bố cục 3 chế độ cực gọn dễ dùng.",
            "Hỗ trợ chuyển đổi tức thì 4 ngôn ngữ giao diện: Tiếng Việt, English, 中文, 日本語.",
            "Hệ thống tài khoản cục bộ (PBKDF2), chế độ Khách dùng ngay và thống kê sử dụng.",
            "Trình kiểm tra & cập nhật phiên bản tích hợp kèm biểu tượng chạy nhanh trên Desktop.",
        ],
    },
    {
        "phien_ban": "1.5.0",
        "ngay": "2026-11-28",
        "tieu_de": "Phụ đề âm thanh realtime & Lồng tiếng offline",
        "thay_doi": [
            "Bổ sung pipeline nghe âm thanh hệ thống kèm phụ đề song ngữ realtime.",
            "Tích hợp lồng tiếng Việt trực tiếp (giọng Nam / Nữ / Tự động) với tự động giảm nhẹ tiếng gốc.",
            "Tối ưu tốc độ phản hồi cho YouTube, phim và game thời gian thực.",
        ],
    },
    {
        "phien_ban": "1.0.0",
        "ngay": "2026-10-10",
        "tieu_de": "Phát hành đầu tiên — Dịch truyện tranh 2 tầng",
        "thay_doi": [
            "Phát hiện bóng thoại tự động cho Manga / Manhwa và xếp chữ tiếng Việt đẹp mắt.",
            "Hỗ trợ dịch AI theo ngữ cảnh bộ truyện (Gemini / OpenAI-compatible / Ollama) và chế độ Miễn phí.",
            "Thanh điều khiển nổi gọn nhẹ kèm phím tắt F6 / F7 / F8 / F9 / F10.",
        ],
    },
]

_RE_SEMVER = re.compile(
    r"^\s*[vV]?(\d+)(?:\.(\d+))?(?:\.(\d+))?(?:-([0-9A-Za-z.-]+))?(?:\+[0-9A-Za-z.-]+)?\s*$"
)
_RE_SHA256 = re.compile(r"\b([a-fA-F0-9]{64})\b")

# Danh mục tệp/thư mục nhạy cảm TUYỆT ĐỐI không bị ghi đè khi giải nén gói cập nhật
_BO_QUA_KHI_CAP_NHAT = {
    "cau_hinh_ai.json",
    "tu_dien_tuy_chinh.json",
    "venv",
    ".git",
    "models",
    "__pycache__",
}


def phan_tich_semver(phien_ban: str) -> tuple[int, int, int, tuple]:
    """
    Phân tích chuỗi phiên bản thành (major, minor, patch, prerelease_tuple).
    Bản phát hành chính thức có prerelease = () và luôn lớn hơn bản pre-release cùng số.
    """
    m = _RE_SEMVER.match(str(phien_ban or ""))
    if not m:
        return (0, 0, 0, ("",))
    major = int(m.group(1) or 0)
    minor = int(m.group(2) or 0)
    patch = int(m.group(3) or 0)
    pre_raw = m.group(4) or ""
    if not pre_raw:
        return (major, minor, patch, ())
    parts = []
    for p in pre_raw.split("."):
        if p.isdigit():
            parts.append((0, int(p)))
        else:
            parts.append((1, p.lower()))
    return (major, minor, patch, tuple(parts))


def so_sanh_phien_ban(a: str, b: str) -> int:
    """
    So sánh semver chuẩn giữa a và b:
    - Trả -1 nếu a < b
    - Trả  0 nếu a == b
    - Trả  1 nếu a > b
    """
    ma, na, pa, prea = phan_tich_semver(a)
    mb, nb, pb, preb = phan_tich_semver(b)
    if (ma, na, pa) != (mb, nb, pb):
        return -1 if (ma, na, pa) < (mb, nb, pb) else 1
    if prea == preb:
        return 0
    # Bản chính thức (pre == ()) lớn hơn pre-release
    if not prea:
        return 1
    if not preb:
        return -1
    return -1 if prea < preb else 1


def _chuan_hoa_chuoi_ver(v: str) -> str:
    s = str(v or "").strip()
    if s.lower().startswith("v"):
        s = s[1:]
    return s


def _trich_xuat_sha256(ghi_chu: str) -> str:
    """Tìm mã kiểm tra SHA-256 (nếu có) trong phần mô tả bản phát hành."""
    if not ghi_chu:
        return ""
    for dong in str(ghi_chu).splitlines():
        if "sha256" in dong.lower() or "sha-256" in dong.lower():
            m = _RE_SHA256.search(dong)
            if m:
                return m.group(1).lower()
    return ""


def _tinh_sha256_file(duong_dan: str) -> str:
    h = hashlib.sha256()
    with open(duong_dan, "rb") as f:
        for khoi in iter(lambda: f.read(65536), b""):
            h.update(khoi)
    return h.hexdigest().lower()


class TrinhCapNhat:
    """Kiểm tra phiên bản mới và thực hiện cập nhật an toàn cho AutoTranslator."""

    def __init__(
        self,
        phien_ban_hien_tai: str = PHIEN_BAN_HIEN_TAI,
        repo: str = REPO_MAC_DINH,
        thu_muc_ung_dung: str | None = None,
        timeout: int = 12,
    ):
        self.phien_ban_hien_tai = _chuan_hoa_chuoi_ver(phien_ban_hien_tai) or PHIEN_BAN_HIEN_TAI
        self.repo = (repo or REPO_MAC_DINH).strip().strip("/")
        self.thu_muc_ung_dung = os.path.abspath(
            thu_muc_ung_dung or os.path.dirname(os.path.abspath(__file__))
        )
        self.timeout = max(3, int(timeout or 12))

    def _thu_muc_du_lieu_cap_nhat(self) -> str:
        """Ưu tiên %LOCALAPPDATA%\\AutoTranslator, tự dự phòng sang temp nếu bị giới hạn quyền."""
        ung_vien = []
        if os.environ.get("LOCALAPPDATA"):
            ung_vien.append(os.path.join(os.environ["LOCALAPPDATA"], "AutoTranslator"))
        ung_vien.append(os.path.join(tempfile.gettempdir(), "AutoTranslator"))
        for path in ung_vien:
            try:
                os.makedirs(path, exist_ok=True)
                probe = os.path.join(path, f".probe_{os.getpid()}")
                with open(probe, "w", encoding="utf-8") as f:
                    f.write("ok")
                os.remove(probe)
                return path
            except OSError:
                continue
        return tempfile.gettempdir()

    def _ghi_nhat_ky(self, thong_diep: str) -> None:
        """Ghi nhật ký cập nhật cục bộ (TUYỆT ĐỐI không ghi token hay api_key)."""
        try:
            log_path = os.path.join(self._thu_muc_du_lieu_cap_nhat(), "nhat_ky_cap_nhat.log")
            ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
            with open(log_path, "a", encoding="utf-8") as f:
                f.write(f"[{ts}] {thong_diep}\n")
        except Exception:
            pass

    def _la_kho_git(self) -> bool:
        return os.path.isdir(os.path.join(self.thu_muc_ung_dung, ".git"))

    def _tao_headers_github(self, github_token: str = "") -> dict:
        headers = {
            "Accept": "application/vnd.github+json",
            "User-Agent": f"AutoTranslator/{self.phien_ban_hien_tai}",
        }
        tok = str(github_token or "").strip()
        if tok:
            headers["Authorization"] = f"Bearer {tok}"
        return headers

    def _ket_qua_co_ban(self, trang_thai: str, ok: bool, thong_bao: str, **extra) -> dict:
        kq = {
            "ok": ok,
            "trang_thai": trang_thai,
            "phien_ban_hien_tai": self.phien_ban_hien_tai,
            "phien_ban_moi": self.phien_ban_hien_tai,
            "ghi_chu": "",
            "ngay_phat_hanh": "",
            "url_trang": f"https://github.com/{self.repo}/releases",
            "url_tai": "",
            "sha256": "",
            "phuong_thuc": "git" if self._la_kho_git() else "zip",
            "thong_bao": thong_bao,
        }
        kq.update(extra)
        return kq

    def kiem_tra_cap_nhat(self, github_token: str = "", url_manifest: str = "") -> dict:
        """
        Kiểm tra phiên bản mới từ manifest JSON tùy chọn hoặc GitHub Releases API.
        Trả về dict với khóa 'trang_thai' thuộc:
        'co_ban_moi' | 'moi_nhat' | 'repo_rieng_tu' | 'khong_co_release' | 'loi_mang'.
        """
        if str(url_manifest or "").strip():
            return self._kiem_tra_manifest(str(url_manifest).strip(), github_token=github_token)
        return self._kiem_tra_github_release(github_token=github_token)

    def _kiem_tra_manifest(self, url_manifest: str, github_token: str = "") -> dict:
        headers = {"User-Agent": f"AutoTranslator/{self.phien_ban_hien_tai}"}
        if str(github_token or "").strip():
            headers["Authorization"] = f"Bearer {str(github_token).strip()}"
        try:
            resp = requests.get(url_manifest, headers=headers, timeout=self.timeout)
        except requests.RequestException:
            return self._ket_qua_co_ban(
                "loi_mang", False, "Không thể kết nối máy chủ cập nhật. Vui lòng kiểm tra mạng."
            )

        if resp.status_code in (401, 403):
            return self._ket_qua_co_ban(
                "repo_rieng_tu", False, "Nguồn cập nhật yêu cầu quyền truy cập (Token)."
            )
        if resp.status_code == 404:
            return self._ket_qua_co_ban(
                "khong_co_release", False, "Không tìm thấy tệp thông tin phát hành."
            )
        if resp.status_code >= 400:
            return self._ket_qua_co_ban(
                "loi_mang", False, f"Máy chủ cập nhật phản hồi mã {resp.status_code}."
            )

        try:
            data = resp.json()
        except Exception:
            return self._ket_qua_co_ban("loi_mang", False, "Dữ liệu manifest không hợp lệ.")

        ver_moi = _chuan_hoa_chuoi_ver(
            data.get("version") or data.get("phien_ban") or data.get("tag_name") or ""
        )
        if not ver_moi:
            return self._ket_qua_co_ban("khong_co_release", False, "Manifest chưa có số phiên bản.")

        ghi_chu = str(data.get("notes") or data.get("ghi_chu") or data.get("body") or "").strip()
        url_tai = str(data.get("download_url") or data.get("url_tai") or "").strip()
        url_trang = str(data.get("html_url") or data.get("url_trang") or url_manifest).strip()
        sha256 = str(data.get("sha256") or _trich_xuat_sha256(ghi_chu)).strip().lower()
        ngay = str(data.get("published_at") or data.get("ngay_phat_hanh") or "")[:10]

        return self._danh_gia_phien_ban(ver_moi, ghi_chu, ngay, url_trang, url_tai, sha256)

    def _kiem_tra_github_release(self, github_token: str = "") -> dict:
        headers = self._tao_headers_github(github_token)
        url_latest = f"https://api.github.com/repos/{self.repo}/releases/latest"

        try:
            resp = requests.get(url_latest, headers=headers, timeout=self.timeout)
        except requests.RequestException:
            return self._ket_qua_co_ban(
                "loi_mang", False, "Không thể kết nối GitHub. Vui lòng kiểm tra mạng."
            )

        if resp.status_code in (401, 403):
            return self._ket_qua_co_ban(
                "repo_rieng_tu",
                False,
                "Kho mã nguồn ở chế độ riêng tư hoặc cần GitHub Token hợp lệ.",
            )

        if resp.status_code == 404:
            # Phân biệt repo private (trả 404 khi chưa có token) với repo công khai chưa có release
            if not str(github_token or "").strip():
                try:
                    r_repo = requests.get(
                        f"https://api.github.com/repos/{self.repo}",
                        headers=headers,
                        timeout=self.timeout,
                    )
                    if r_repo.status_code in (401, 403, 404):
                        return self._ket_qua_co_ban(
                            "repo_rieng_tu",
                            False,
                            "Kho mã nguồn đang ở chế độ riêng tư. Hãy nhập GitHub Token để kiểm tra.",
                        )
                except requests.RequestException:
                    return self._ket_qua_co_ban(
                        "loi_mang", False, "Không thể kiểm tra trạng thái kho mã nguồn."
                    )
            return self._ket_qua_co_ban(
                "khong_co_release",
                False,
                "Kho mã nguồn chưa có bản phát hành chính thức (Release) nào.",
            )

        if resp.status_code >= 400:
            return self._ket_qua_co_ban(
                "loi_mang", False, f"GitHub API phản hồi mã lỗi {resp.status_code}."
            )

        try:
            data = resp.json()
        except Exception:
            return self._ket_qua_co_ban("loi_mang", False, "Phản hồi từ GitHub không đúng định dạng JSON.")

        ver_moi = _chuan_hoa_chuoi_ver(data.get("tag_name") or data.get("name") or "")
        if not ver_moi:
            return self._ket_qua_co_ban("khong_co_release", False, "Không đọc được số phiên bản từ bản phát hành.")

        ghi_chu = str(data.get("body") or "").strip()
        ngay = str(data.get("published_at") or "")[:10]
        url_trang = str(data.get("html_url") or f"https://github.com/{self.repo}/releases").strip()

        # Ưu tiên asset .zip do tác giả đính kèm, dự phòng về zipball_url của GitHub
        url_tai = ""
        sha256 = _trich_xuat_sha256(ghi_chu)
        for asset in data.get("assets") or []:
            ten_asset = str(asset.get("name") or "").lower()
            if ten_asset.endswith(".zip"):
                url_tai = str(asset.get("browser_download_url") or "").strip()
                digest = str(asset.get("digest") or "").strip().lower()
                if digest.startswith("sha256:"):
                    sha256 = digest.split(":", 1)[1].strip()
                break
        if not url_tai:
            url_tai = str(data.get("zipball_url") or "").strip()

        return self._danh_gia_phien_ban(ver_moi, ghi_chu, ngay, url_trang, url_tai, sha256)

    def _danh_gia_phien_ban(
        self,
        ver_moi: str,
        ghi_chu: str,
        ngay: str,
        url_trang: str,
        url_tai: str,
        sha256: str,
    ) -> dict:
        cmp = so_sanh_phien_ban(self.phien_ban_hien_tai, ver_moi)
        phuong_thuc = "zip" if url_tai else ("git" if self._la_kho_git() else "manual")
        if cmp < 0:
            return self._ket_qua_co_ban(
                "co_ban_moi",
                True,
                f"Đã có phiên bản mới v{ver_moi} (hiện tại: v{self.phien_ban_hien_tai}).",
                phien_ban_moi=ver_moi,
                ghi_chu=ghi_chu,
                ngay_phat_hanh=ngay,
                url_trang=url_trang,
                url_tai=url_tai,
                sha256=sha256,
                phuong_thuc=phuong_thuc,
            )
        return self._ket_qua_co_ban(
            "moi_nhat",
            True,
            f"Bạn đang dùng phiên bản mới nhất (v{self.phien_ban_hien_tai}).",
            phien_ban_moi=ver_moi,
            ghi_chu=ghi_chu,
            ngay_phat_hanh=ngay,
            url_trang=url_trang,
            url_tai=url_tai,
            sha256=sha256,
            phuong_thuc=phuong_thuc,
        )

    @staticmethod
    def _bao_tien_do(on_tien_do, phan_tram: int, thong_diep: str) -> None:
        if callable(on_tien_do):
            try:
                on_tien_do(max(0, min(100, int(phan_tram))), str(thong_diep))
            except Exception:
                pass

    def thuc_hien_cap_nhat(
        self,
        thong_tin: dict,
        on_tien_do=None,
        github_token: str = "",
    ) -> dict:
        """
        Thực hiện cập nhật an toàn:
        - Nếu chọn 'git' hoặc không có url_tai mà đang trong kho git sạch: chạy git pull --ff-only.
        - Nếu có url_tai (.zip): tải về thư mục tạm, kiểm tra SHA-256 (nếu có),
          sao lưu file cũ, giải nén có kiểm tra path traversal và bảo toàn cau_hinh_ai.json.
        """
        info = dict(thong_tin or {})
        url_tai = str(info.get("url_tai") or "").strip()
        phuong_thuc = str(info.get("phuong_thuc") or "").strip().lower()

        if phuong_thuc == "git" or (not url_tai and self._la_kho_git()):
            return self._cap_nhat_bang_git(on_tien_do=on_tien_do)
        if url_tai:
            return self._cap_nhat_bang_zip(
                url_tai=url_tai,
                sha256_ky_vong=str(info.get("sha256") or "").strip().lower(),
                phien_ban_moi=str(info.get("phien_ban_moi") or ""),
                on_tien_do=on_tien_do,
                github_token=github_token,
            )
        return {
            "ok": False,
            "phuong_thuc": "manual",
            "can_khoi_dong_lai": False,
            "thong_bao": "Không có gói tải tự động. Vui lòng mở trang phát hành để tải thủ công.",
            "url_trang": str(info.get("url_trang") or ""),
        }

    def _cap_nhat_bang_git(self, on_tien_do=None) -> dict:
        self._bao_tien_do(on_tien_do, 10, "Đang kiểm tra trạng thái kho Git...")
        if not self._la_kho_git():
            return {
                "ok": False,
                "phuong_thuc": "git",
                "can_khoi_dong_lai": False,
                "thong_bao": "Thư mục ứng dụng không phải kho Git.",
            }
        try:
            st = subprocess.run(
                ["git", "status", "--porcelain", "-uno"],
                cwd=self.thu_muc_ung_dung,
                capture_output=True,
                text=True,
                timeout=15,
            )
            if st.returncode != 0:
                return {
                    "ok": False,
                    "phuong_thuc": "git",
                    "can_khoi_dong_lai": False,
                    "thong_bao": "Không thể kiểm tra Git trên máy.",
                }
            if st.stdout.strip():
                return {
                    "ok": False,
                    "phuong_thuc": "git",
                    "can_khoi_dong_lai": False,
                    "thong_bao": "Có thay đổi mã nguồn chưa lưu trong kho Git; hủy cập nhật để tránh mất dữ liệu.",
                }

            rev = subprocess.run(
                ["git", "rev-parse", "HEAD"],
                cwd=self.thu_muc_ung_dung,
                capture_output=True,
                text=True,
                timeout=10,
            )
            head_cu = rev.stdout.strip()
            self._ghi_nhat_ky(f"Bắt đầu git pull --ff-only từ HEAD={head_cu}")
            self._bao_tien_do(on_tien_do, 45, "Đang kéo mã nguồn mới (git pull --ff-only)...")

            pull = subprocess.run(
                ["git", "pull", "--ff-only"],
                cwd=self.thu_muc_ung_dung,
                capture_output=True,
                text=True,
                timeout=60,
            )
            if pull.returncode != 0:
                loi = (pull.stderr or pull.stdout or "git pull thất bại").strip()[:240]
                self._ghi_nhat_ky(f"git pull thất bại: {loi}")
                return {
                    "ok": False,
                    "phuong_thuc": "git",
                    "can_khoi_dong_lai": False,
                    "thong_bao": f"Không thể kéo bản mới bằng Git: {loi}",
                }

            self._bao_tien_do(on_tien_do, 100, "Cập nhật Git hoàn tất!")
            self._ghi_nhat_ky(f"git pull thành công (HEAD cũ={head_cu}).")
            return {
                "ok": True,
                "phuong_thuc": "git",
                "can_khoi_dong_lai": True,
                "head_truoc_do": head_cu,
                "thong_bao": "Cập nhật hoàn tất! Vui lòng khởi động lại AutoTranslator.",
            }
        except Exception as e:
            return {
                "ok": False,
                "phuong_thuc": "git",
                "can_khoi_dong_lai": False,
                "thong_bao": f"Lỗi khi cập nhật bằng Git: {e}",
            }

    def _cap_nhat_bang_zip(
        self,
        url_tai: str,
        sha256_ky_vong: str = "",
        phien_ban_moi: str = "",
        on_tien_do=None,
        github_token: str = "",
    ) -> dict:
        goc_tam = os.path.join(self._thu_muc_du_lieu_cap_nhat(), "cap_nhat_tam")
        os.makedirs(goc_tam, exist_ok=True)
        ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        file_zip = os.path.join(goc_tam, f"update_{ts}.zip")
        thu_muc_giai_nen = os.path.join(goc_tam, f"extract_{ts}")
        thu_muc_sao_luu = os.path.join(
            self._thu_muc_du_lieu_cap_nhat(), f"backup_v{self.phien_ban_hien_tai}_{ts}"
        )

        headers = self._tao_headers_github(github_token)
        self._bao_tien_do(on_tien_do, 10, "Đang tải gói cập nhật...")
        try:
            with requests.get(url_tai, headers=headers, stream=True, timeout=max(30, self.timeout)) as r:
                if r.status_code >= 400:
                    return {
                        "ok": False,
                        "phuong_thuc": "zip",
                        "can_khoi_dong_lai": False,
                        "thong_bao": f"Tải gói cập nhật thất bại (HTTP {r.status_code}).",
                    }
                tong = int(r.headers.get("Content-Length") or 0)
                da_tai = 0
                with open(file_zip, "wb") as f:
                    for chunk in r.iter_content(chunk_size=65536):
                        if not chunk:
                            continue
                        f.write(chunk)
                        da_tai += len(chunk)
                        if tong > 0:
                            pt = 10 + int(da_tai / tong * 45)
                            self._bao_tien_do(on_tien_do, pt, "Đang tải gói cập nhật...")
        except Exception as e:
            self._xoa_an_toan(file_zip)
            return {
                "ok": False,
                "phuong_thuc": "zip",
                "can_khoi_dong_lai": False,
                "thong_bao": f"Lỗi khi tải gói cập nhật: {e}",
            }

        # Kiểm tra mã băm SHA-256 nếu bản phát hành cung cấp
        self._bao_tien_do(on_tien_do, 60, "Đang kiểm tra toàn vẹn gói tải về...")
        sha_thuc = _tinh_sha256_file(file_zip)
        if sha256_ky_vong and sha_thuc != sha256_ky_vong:
            self._xoa_an_toan(file_zip)
            self._ghi_nhat_ky(f"Hủy cập nhật: SHA-256 không khớp (kỳ vọng {sha256_ky_vong}, thực tế {sha_thuc}).")
            return {
                "ok": False,
                "phuong_thuc": "zip",
                "can_khoi_dong_lai": False,
                "thong_bao": "Gói cập nhật không khớp mã kiểm tra SHA-256. Đã hủy để bảo vệ ứng dụng.",
            }

        # Giải nén an toàn ra thư mục tạm & chặn path traversal (Zip Slip)
        self._bao_tien_do(on_tien_do, 70, "Đang giải nén gói cập nhật...")
        try:
            os.makedirs(thu_muc_giai_nen, exist_ok=True)
            with zipfile.ZipFile(file_zip, "r") as zf:
                bad = zf.testzip()
                if bad is not None:
                    raise ValueError(f"Tệp nén bị hỏng tại: {bad}")
                goc_abs = os.path.abspath(thu_muc_giai_nen)
                for member in zf.infolist():
                    dich = os.path.abspath(os.path.join(goc_abs, member.filename))
                    if not (dich == goc_abs or dich.startswith(goc_abs + os.sep)):
                        raise ValueError("Phát hiện đường dẫn không hợp lệ trong gói nén.")
                zf.extractall(goc_abs)
        except Exception as e:
            self._xoa_an_toan(file_zip)
            self._xoa_an_toan(thu_muc_giai_nen)
            return {
                "ok": False,
                "phuong_thuc": "zip",
                "can_khoi_dong_lai": False,
                "thong_bao": f"Không thể giải nén gói cập nhật: {e}",
            }

        # Nếu zip bọc trong 1 thư mục gốc duy nhất (chuẩn GitHub zipball), đi vào trong thư mục đó
        muc_con = os.listdir(thu_muc_giai_nen)
        nguon_copy = thu_muc_giai_nen
        if len(muc_con) == 1 and os.path.isdir(os.path.join(thu_muc_giai_nen, muc_con[0])):
            nguon_copy = os.path.join(thu_muc_giai_nen, muc_con[0])

        # Sao lưu các tệp sắp thay thế và chép an toàn (tuyệt đối bỏ qua cau_hinh_ai.json / venv / models)
        self._bao_tien_do(on_tien_do, 85, "Đang sao lưu và áp dụng tệp mới...")
        da_ghi_de = []
        try:
            os.makedirs(thu_muc_sao_luu, exist_ok=True)
            for root, dirs, files in os.walk(nguon_copy):
                rel_dir = os.path.relpath(root, nguon_copy)
                parts_dir = [] if rel_dir == "." else rel_dir.split(os.sep)
                # Loại bỏ thư mục bị cấm ngay từ bước duyệt
                dirs[:] = [d for d in dirs if d not in _BO_QUA_KHI_CAP_NHAT]
                if any(p in _BO_QUA_KHI_CAP_NHAT for p in parts_dir):
                    continue
                for fname in files:
                    if fname in _BO_QUA_KHI_CAP_NHAT:
                        continue
                    src_f = os.path.join(root, fname)
                    rel_f = os.path.relpath(src_f, nguon_copy)
                    dst_f = os.path.join(self.thu_muc_ung_dung, rel_f)
                    if os.path.exists(dst_f):
                        bak_f = os.path.join(thu_muc_sao_luu, rel_f)
                        os.makedirs(os.path.dirname(bak_f), exist_ok=True)
                        shutil.copy2(dst_f, bak_f)
                        da_ghi_de.append((dst_f, bak_f))
                    os.makedirs(os.path.dirname(dst_f), exist_ok=True)
                    shutil.copy2(src_f, dst_f)

            self._bao_tien_do(on_tien_do, 100, "Cập nhật hoàn tất!")
            self._ghi_nhat_ky(
                f"Cập nhật ZIP thành công -> v{phien_ban_moi or '?'} (sha256={sha_thuc[:12]}, backup={thu_muc_sao_luu})"
            )
            return {
                "ok": True,
                "phuong_thuc": "zip",
                "can_khoi_dong_lai": True,
                "sao_luu": thu_muc_sao_luu,
                "sha256": sha_thuc,
                "thong_bao": "Cập nhật hoàn tất! Vui lòng khởi động lại AutoTranslator.",
            }
        except Exception as e:
            # Khôi phục từ bản sao lưu nếu có lỗi giữa chừng
            for dst_f, bak_f in reversed(da_ghi_de):
                try:
                    shutil.copy2(bak_f, dst_f)
                except Exception:
                    pass
            self._ghi_nhat_ky(f"Lỗi khi ghi đè tệp cập nhật (đã khôi phục): {e}")
            return {
                "ok": False,
                "phuong_thuc": "zip",
                "can_khoi_dong_lai": False,
                "thong_bao": f"Cập nhật gặp lỗi và đã khôi phục an toàn: {e}",
            }
        finally:
            self._xoa_an_toan(file_zip)
            self._xoa_an_toan(thu_muc_giai_nen)

    @staticmethod
    def _xoa_an_toan(path: str) -> None:
        try:
            if os.path.isdir(path):
                shutil.rmtree(path, ignore_errors=True)
            elif os.path.isfile(path):
                os.remove(path)
        except Exception:
            pass
