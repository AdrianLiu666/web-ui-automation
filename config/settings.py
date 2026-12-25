"""浏览器和输出配置。终端与 PyCharm 使用相同的环境变量。"""

import os
from datetime import datetime
from functools import cache
from pathlib import Path
from tempfile import mkdtemp

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
BAIDU_URL = "https://www.baidu.com/"


def read_switch(name: str, default: str = "0") -> bool:
    """只接受 0 或 1，避免把字符串 "0" 当作真值。"""
    value = os.getenv(name, default)
    if value not in ("0", "1"):
        raise ValueError(f"{name} 只支持 0 或 1")
    return value == "1"


BROWSER = os.getenv("UI_BROWSER", "chromium").strip().lower()
if BROWSER not in ("chromium", "firefox", "webkit"):
    raise ValueError("UI_BROWSER 只支持 chromium、firefox、webkit")

# Playwright 将 0 视为无限等待。为避免网络异常时一直挂起，这里只接受正整数。
try:
    TIMEOUT_MS = int(os.getenv("UI_TIMEOUT_MS", "15000"))
except ValueError:
    raise ValueError("UI_TIMEOUT_MS 必须为正整数，单位为毫秒") from None
if TIMEOUT_MS <= 0:
    raise ValueError("UI_TIMEOUT_MS 必须为正整数，单位为毫秒")

SHOW_BROWSER = read_switch("SHOW_BROWSER", "1")
SAVE_TRACE = read_switch("SAVE_TRACE")


@cache
def run_directory() -> Path:
    """同一次命令的日志、截图和报告共用一个目录。仅收集用例时不创建目录。"""
    if REPORTS.is_symlink():
        raise ValueError("请使用项目内的真实 reports 目录")
    REPORTS.mkdir(exist_ok=True)
    prefix = datetime.now().strftime("run-%Y%m%d-%H%M%S-")
    return Path(mkdtemp(prefix=prefix, dir=REPORTS))
