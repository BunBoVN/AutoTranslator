# -*- coding: utf-8 -*-
"""
Tiện ích tạo biểu tượng (shortcut) AutoTranslator.lnk trên Desktop Windows.
- Tự dò chính xác thư mục Desktop thực tế (hỗ trợ cả OneDrive Desktop tiếng Việt 'Máy tính').
- Trỏ tới AutoTranslator.vbs (chạy bằng pythonw.exe, không hiện cửa sổ CMD đen).
- Gắn biểu tượng assets\\icon.ico đa kích thước cho Desktop & Taskbar.
"""

import base64
import ctypes
import os
import subprocess
import sys

_THU_MUC_DU_AN_MAC_DINH = os.path.dirname(os.path.abspath(__file__))
_MO_TA_SHORTCUT = "AutoTranslator - Game · Video · Voice"


def _chay_powershell_unicode(script_ps: str, timeout: int = 20) -> subprocess.CompletedProcess:
    """Chạy đoạn PowerShell bằng -EncodedCommand UTF-16LE để bảo toàn 100% đường dẫn Unicode."""
    encoded = base64.b64encode(script_ps.encode("utf-16le")).decode("ascii")
    creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    return subprocess.run(
        [
            "powershell.exe",
            "-NoProfile",
            "-NonInteractive",
            "-ExecutionPolicy",
            "Bypass",
            "-EncodedCommand",
            encoded,
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        creationflags=creationflags,
    )


def lay_thu_muc_desktop() -> str:
    """
    Dò thư mục Desktop thực tế trên Windows (kể cả OneDrive Desktop như 'OneDrive\\Máy tính').
    Ưu tiên WScript.Shell.SpecialFolders('Desktop'), dự phòng Win32 SHGetFolderPathW.
    """
    if sys.platform == "win32":
        # Cách 1: Win32 SHGetFolderPathW (CSIDL_DESKTOPDIRECTORY = 0x0010) - cực nhanh, chuẩn Unicode
        try:
            buf = ctypes.create_unicode_buffer(1024)
            hr = ctypes.windll.shell32.SHGetFolderPathW(None, 0x0010, None, 0, buf)
            if hr == 0 and buf.value and os.path.isdir(buf.value):
                return buf.value
        except Exception:
            pass

        # Cách 2: WScript.Shell.SpecialFolders("Desktop")
        try:
            res = _chay_powershell_unicode(
                '[Console]::OutputEncoding = [System.Text.Encoding]::UTF8; '
                '$ws = New-Object -ComObject WScript.Shell; '
                'Write-Output $ws.SpecialFolders("Desktop")'
            )
            duong_dan = (res.stdout or "").strip().splitlines()
            if duong_dan and os.path.isdir(duong_dan[-1].strip()):
                return duong_dan[-1].strip()
        except Exception:
            pass

    return os.path.join(os.path.expanduser("~"), "Desktop")


def _escape_ps_single(s: str) -> str:
    return str(s).replace("'", "''")


def tao_shortcut_desktop(
    thu_muc_du_an: str | None = None,
    thu_muc_desktop: str | None = None,
    ten_shortcut: str = "AutoTranslator",
) -> dict:
    """
    Tạo shortcut AutoTranslator.lnk trên Desktop Windows trỏ tới AutoTranslator.vbs
    với IconLocation = assets\\icon.ico và WorkingDirectory = thư mục dự án.
    """
    app_dir = os.path.abspath(thu_muc_du_an or _THU_MUC_DU_AN_MAC_DINH)
    target_vbs = os.path.join(app_dir, "AutoTranslator.vbs")
    icon_path = os.path.join(app_dir, "assets", "icon.ico")

    if not os.path.isfile(target_vbs):
        return {
            "ok": False,
            "duong_dan_lnk": "",
            "desktop": "",
            "target": target_vbs,
            "icon": icon_path,
            "thong_bao": f"Không tìm thấy trình khởi chạy: {target_vbs}",
        }

    desktop = os.path.abspath(thu_muc_desktop) if thu_muc_desktop else lay_thu_muc_desktop()
    if not desktop:
        return {
            "ok": False,
            "duong_dan_lnk": "",
            "desktop": "",
            "target": target_vbs,
            "icon": icon_path,
            "thong_bao": "Không xác định được thư mục Desktop Windows.",
        }

    ten_sach = str(ten_shortcut or "AutoTranslator").strip()
    if not ten_sach.lower().endswith(".lnk"):
        ten_sach += ".lnk"
    lnk_path = os.path.join(desktop, ten_sach)

    icon_loc = f"{icon_path},0" if os.path.isfile(icon_path) else ""

    # Dùng WScript.Shell để tạo shortcut chuẩn Windows (.lnk) hỗ trợ đường dẫn tiếng Việt
    ps_script = "\n".join(
        [
            "[Console]::OutputEncoding = [System.Text.Encoding]::UTF8",
            "$ErrorActionPreference = 'Stop'",
            "$ws = New-Object -ComObject WScript.Shell",
            f"$desktop = '{_escape_ps_single(desktop)}'",
            "if (-not $desktop) { $desktop = $ws.SpecialFolders('Desktop') }",
            f"$lnkPath = '{_escape_ps_single(lnk_path)}'",
            "$sc = $ws.CreateShortcut($lnkPath)",
            f"$sc.TargetPath = '{_escape_ps_single(target_vbs)}'",
            f"$sc.WorkingDirectory = '{_escape_ps_single(app_dir)}'",
            f"$sc.Description = '{_escape_ps_single(_MO_TA_SHORTCUT)}'",
            "$sc.WindowStyle = 1",
            (f"$sc.IconLocation = '{_escape_ps_single(icon_loc)}'" if icon_loc else ""),
            "$sc.Save()",
            "Write-Output $lnkPath",
        ]
    )

    try:
        res = _chay_powershell_unicode(ps_script)
        if res.returncode != 0:
            loi = (res.stderr or res.stdout or "Lỗi PowerShell không xác định").strip()
            return {
                "ok": False,
                "duong_dan_lnk": lnk_path,
                "desktop": desktop,
                "target": target_vbs,
                "icon": icon_path,
                "thong_bao": f"Không tạo được shortcut Desktop: {loi}",
            }
        if not os.path.isfile(lnk_path):
            return {
                "ok": False,
                "duong_dan_lnk": lnk_path,
                "desktop": desktop,
                "target": target_vbs,
                "icon": icon_path,
                "thong_bao": "Lệnh hoàn tất nhưng chưa thấy tệp shortcut được tạo.",
            }
        # Báo Windows Explorer làm mới cache biểu tượng Desktop ngay lập tức
        try:
            ctypes.windll.shell32.SHChangeNotify(0x08000000, 0x0000, None, None)
        except Exception:
            pass
        return {
            "ok": True,
            "duong_dan_lnk": lnk_path,
            "desktop": desktop,
            "target": target_vbs,
            "icon": icon_path,
            "thong_bao": f"Đã tạo biểu tượng AutoTranslator trên Desktop: {lnk_path}",
        }
    except Exception as e:
        return {
            "ok": False,
            "duong_dan_lnk": lnk_path,
            "desktop": desktop,
            "target": target_vbs,
            "icon": icon_path,
            "thong_bao": f"Lỗi khi tạo shortcut Desktop: {e}",
        }


def kiem_tra_shortcut_desktop(ten_shortcut: str = "AutoTranslator") -> dict:
    """Kiểm tra trạng thái shortcut AutoTranslator.lnk trên Desktop."""
    desktop = lay_thu_muc_desktop()
    ten_sach = str(ten_shortcut or "AutoTranslator").strip()
    if not ten_sach.lower().endswith(".lnk"):
        ten_sach += ".lnk"
    lnk_path = os.path.join(desktop, ten_sach)
    return {
        "ton_tai": os.path.isfile(lnk_path),
        "duong_dan_lnk": lnk_path,
        "desktop": desktop,
    }


if __name__ == "__main__":
    ket_qua = tao_shortcut_desktop()
    print(ket_qua["thong_bao"])
    sys.exit(0 if ket_qua["ok"] else 1)
