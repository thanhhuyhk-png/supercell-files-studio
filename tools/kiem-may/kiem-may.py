#!/usr/bin/env python3
"""Công cụ K1 — Kiểm tra độ sẵn sàng của máy cho Kit Goha Thảm Họa US (B0 -> B8).

TUYỆT ĐỐI không in giá trị khóa API; ưu tiên kiểm tra Goha Key Vault (gk) và .env dự phòng.
Cách chạy:
    python tools/kiem-may/kiem-may.py
    python tools/kiem-may/kiem-may.py --ghi-ket-qua
"""
from __future__ import annotations

import argparse
import importlib.util
import os
import platform
import shutil
import socket
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

REQUIRED_PY_PKGS = [
    ("numpy", "numpy"),
    ("PIL", "pillow"),
    ("cv2", "opencv-python"),
    ("soundfile", "soundfile"),
    ("scipy", "scipy"),
    ("requests", "requests"),
    ("yt_dlp", "yt-dlp"),
    ("openpyxl", "openpyxl"),
    ("fontTools", "fonttools"),
]

OPTIONAL_PY_PKGS = [
    ("google.genai", "google-genai"),
    ("anthropic", "anthropic"),
    ("elevenlabs", "elevenlabs"),
    ("playwright", "playwright"),
    ("pytest", "pytest"),
]

ENV_KEYS_REQUIRED = ["GEMINI_API_KEY", "ELEVENLABS_API_KEY"]
ENV_KEYS_OPTIONAL = ["ELEVENLABS_API_KEY_1", "ELEVENLABS_API_KEY_2", "ANTHROPIC_API_KEY", "RUNPOD_API_KEY", "X_BEARER_TOKEN"]


def _cmd_ver(cmd: list[str]) -> str | None:
    exe = shutil.which(cmd[0])
    if not exe:
        return None
    try:
        out = subprocess.check_output([exe, *cmd[1:]], stderr=subprocess.STDOUT, text=True, timeout=8)
        lines = [x.strip() for x in out.splitlines() if x.strip()]
        return lines[0][:80] if lines else "OK"
    except Exception:
        return "có lệnh nhưng không đọc được phiên bản"


def _port_open(port: int) -> bool:
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=1.0):
            return True
    except OSError:
        return False


def _scan_env_keys() -> tuple[Path | None, set[str]]:
    present: set[str] = set()
    found_file: Path | None = None
    for name in (".env", "khoa-api.env"):
        p = ROOT / name
        if p.is_file():
            found_file = p
            for line in p.read_text(encoding="utf-8", errors="ignore").splitlines():
                s = line.strip()
                if not s or s.startswith("#") or "=" not in s:
                    continue
                k, v = s.split("=", 1)
                if k.strip() and v.strip():
                    present.add(k.strip())
    for k in ENV_KEYS_REQUIRED + ENV_KEYS_OPTIONAL:
        if os.environ.get(k, "").strip():
            present.add(k)
    return found_file, present


def _co_mod(mod: str) -> bool:
    try:
        return importlib.util.find_spec(mod) is not None
    except (ModuleNotFoundError, ValueError):
        return False


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Kiểm tra máy cho Kit Goha Thảm Họa US")
    ap.add_argument("--ghi-ket-qua", action="store_true", help="Ghi kết quả vào kiem-may.md ở gốc dự án")
    args = ap.parse_args()

    lines: list[str] = []
    lines.append("# Kết quả kiểm máy (K1 — Kit Goha Thảm Họa US v1.1.0)")
    lines.append(f"- Thời gian: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"- Hệ điều hành: {platform.system()} {platform.release()} ({platform.machine()})")
    lines.append(f"- Python: {sys.version.split()[0]}")

    blockers: list[str] = []

    if sys.version_info < (3, 10):
        blockers.append("Python cần phiên bản >= 3.10")

    ffmpeg_v = _cmd_ver(["ffmpeg", "-version"])
    ffprobe_v = _cmd_ver(["ffprobe", "-version"])
    node_v = _cmd_ver(["node", "--version"])
    npm_v = _cmd_ver(["npm", "--version"])
    git_v = _cmd_ver(["git", "--version"])
    blender_v = _cmd_ver(["blender", "--version"])
    gk_exe = shutil.which("gk")
    vault_daemon = _port_open(19876)

    lines.append("")
    lines.append("## 1. Công cụ dòng lệnh & Quản lý khóa")
    lines.append(f"- Goha Key Vault CLI (gk): {'CO (' + gk_exe + ')' if gk_exe else 'chưa cài (khuyên dùng từ Hệ thống Goha)'}")
    lines.append(f"- Goha Key Vault Daemon (127.0.0.1:19876): {'DANG CHAY' if vault_daemon else 'chưa bật'}")
    lines.append(f"- ffmpeg: {ffmpeg_v or 'THIEU (bắt buộc)'}")
    lines.append(f"- ffprobe: {ffprobe_v or 'THIEU (bắt buộc)'}")
    lines.append(f"- node: {node_v or 'THIEU (bắt buộc cho Remotion Studio)'}")
    lines.append(f"- npm: {npm_v or 'THIEU (bắt buộc cho Remotion Studio)'}")
    lines.append(f"- git: {git_v or 'chưa cài (tùy chọn nếu dùng ZIP)'}")
    lines.append(f"- blender: {blender_v or 'chưa cài (tùy chọn cho nhánh 3D)'}")
    if not ffmpeg_v or not ffprobe_v:
        blockers.append("Thiếu ffmpeg / ffprobe trong PATH")
    if not node_v or not npm_v:
        blockers.append("Thiếu Node.js / npm (cần bản 20+ cho Remotion Studio)")

    lines.append("")
    lines.append("## 2. Thư viện Python")
    missing_req: list[str] = []
    for mod, pip_name in REQUIRED_PY_PKGS:
        ok = _co_mod(mod)
        lines.append(f"- {pip_name}: {'OK' if ok else 'THIEU'}")
        if not ok:
            missing_req.append(pip_name)
    if missing_req:
        blockers.append(f"Thiếu thư viện Python bắt buộc: {', '.join(missing_req)} (chạy: pip install -r requirements.txt)")

    for mod, pip_name in OPTIONAL_PY_PKGS:
        ok = _co_mod(mod)
        lines.append(f"- {pip_name} (tùy chọn/phase chuyên sâu): {'OK' if ok else 'chưa cài'}")

    lines.append("")
    lines.append("## 3. Khóa API (Goha Key Vault khuyên dùng / .env dự phòng — tuyệt đối không in giá trị)")
    env_file, present_keys = _scan_env_keys()
    has_el = any(k in present_keys for k in ("ELEVENLABS_API_KEY", "ELEVENLABS_API_KEY_1", "ELEVENLABS_API_KEY_2"))
    if gk_exe or vault_daemon:
        lines.append("- Nguồn khóa ưu tiên: Goha Key Vault (chạy lệnh gọi API qua `gk run -- <lệnh>` để tự cấp quyền & che [REDACTED])")
    lines.append(f"- Tệp khóa dự phòng (.env): {env_file.name if env_file else 'chưa tạo (không cần nếu đã dùng Goha Key Vault)'}")
    lines.append(f"- GEMINI_API_KEY (env): {'CO' if 'GEMINI_API_KEY' in present_keys else 'chưa nạp trực tiếp (dùng qua Goha Key Vault hoặc điền .env)'}")
    lines.append(f"- ELEVENLABS_API_KEY (_1/_2, env): {'CO' if has_el else 'chưa nạp trực tiếp (dùng qua Goha Key Vault hoặc điền .env)'}")
    for k in ("ANTHROPIC_API_KEY", "RUNPOD_API_KEY", "X_BEARER_TOKEN"):
        lines.append(f"- {k} (env): {'CO' if k in present_keys else 'tùy chọn'}")

    lines.append("")
    lines.append("## 4. Remotion Studio & Cấu hình kênh")
    studio_nm = (ROOT / "studio" / "node_modules").is_dir()
    fonts_ok = (ROOT / "studio" / "public" / "fonts").is_dir()
    hoso_ok = (ROOT / "ho-so-kenh" / "ho-so.md").is_file()
    gpm_ok = _port_open(19995)
    lines.append(f"- studio/node_modules (Remotion): {'CO' if studio_nm else 'chưa cài (chạy: cd studio && npm install)'}")
    lines.append(f"- studio/public/fonts (OFL): {'CO' if fonts_ok else 'chưa có'}")
    lines.append(f"- ho-so-kenh/ho-so.md: {'CO' if hoso_ok else 'chưa tạo (làm ở K2)'}")
    lines.append(f"- GPM Login (127.0.0.1:19995): {'DANG CHAY' if gpm_ok else 'chưa bật (tùy chọn B8)'}")

    lines.append("")
    lines.append("## 5. Kết luận K1")
    if blockers:
        for b in blockers:
            lines.append(f"- [CHẶN] {b}")
        lines.append("K1: chua-xong")
    else:
        lines.append("- Đủ công cụ nền để sang K2 & sản xuất B0 -> B8.")
        lines.append("K1: xong")

    report = "\n".join(lines) + "\n"
    print(report)

    if args.ghi_ket_qua:
        out_path = ROOT / "kiem-may.md"
        out_path.write_text(report, encoding="utf-8", newline="\n")
        print(f"Đã ghi: {out_path}")

    return 1 if blockers else 0


if __name__ == "__main__":
    raise SystemExit(main())
