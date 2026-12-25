"""可选的报告入口。测试文件、节点、-k 和 -m 参数均交给 pytest 处理。"""

import os
import platform
import shutil
import subprocess
import sys
from importlib.metadata import version
from pathlib import Path

import pytest

from config import settings


def generate_report(results: Path) -> bool:
    """使用虚拟环境或 PATH 中的 Allure 2 生成单文件 HTML。"""
    name = "allure.cmd" if os.name == "nt" else "allure"
    local = Path(sys.prefix) / "node_modules" / ".bin" / name
    cli = str(local) if local.is_file() else shutil.which("allure")
    if not cli:
        print("找不到 Allure 2 命令行工具，可用 --results-only 只保存原始结果。", file=sys.stderr)
        return False

    output = results.parent / "allure-report"
    report = output / "index.html"
    try:
        subprocess.run(
            [cli, "generate", str(results), "--single-file", "-o", str(output)],
            check=True,
            env={**os.environ, "ALLURE_NO_ANALYTICS": "true"},
        )
        if not report.is_file():
            raise FileNotFoundError("未生成 index.html")
    except (OSError, subprocess.CalledProcessError) as error:
        print(f"生成报告失败，请检查 Java 和 Allure 2。{error}", file=sys.stderr)
        return False
    print(f"离线报告 {report.as_uri()}")
    return True


def main(args: list[str]) -> int:
    """测试失败时也生成报告，并保留 pytest 的退出码。"""
    options = [arg for arg in args if arg != "--results-only"]
    if {"--collect-only", "--co", "-h", "--help", "-V", "--version"}.intersection(options):
        return pytest.main(options)

    # 本入口按批次创建新目录，避免清理旧报告或把多轮结果混在一起。
    if any(arg.startswith("--alluredir") or arg == "--clean-alluredir" for arg in options):
        print("run.py 自动分配报告目录。如需自定义路径，请直接使用 pytest。", file=sys.stderr)
        return pytest.ExitCode.USAGE_ERROR

    results = settings.run_directory() / "allure-results"
    status = pytest.main([*options, f"--alluredir={results}"])
    if not any(results.glob("*-result.json")):
        print("没有生成测试结果，请检查筛选条件或收集错误。", file=sys.stderr)
        return status or pytest.ExitCode.NO_TESTS_COLLECTED

    # 只写入复现所需的版本和浏览器配置，不导出整份系统环境变量。
    (results / "environment.properties").write_text(
        f"Python={platform.python_version()}\nPlaywright={version('playwright')}\n"
        f"pytest={pytest.__version__}\nBrowser={settings.BROWSER}\n"
        f"Headless={not settings.SHOW_BROWSER}\nTimeoutMs={settings.TIMEOUT_MS}\n",
        encoding="utf-8",
    )
    print(f"Allure 结果目录 {results}", flush=True)
    if "--results-only" in args:
        return status
    generated = generate_report(results)
    return status or (0 if generated else 1)


if __name__ == "__main__":
    # 允许在 PyCharm 直接运行本文件，统一按项目根目录解析 pytest 路径。
    os.chdir(settings.ROOT)
    raise SystemExit(main(sys.argv[1:]))
