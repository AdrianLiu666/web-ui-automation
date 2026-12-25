"""把截图写入当前批次并关联 Allure。真实网页的 Trace 只保存在本机。"""

from pathlib import Path
from uuid import uuid4

import allure
from playwright.sync_api import Locator, Page

from config import settings
from utils.logger import get_logger


def _artifact(folder: str, suffix: str) -> Path:
    # 随机文件名避免互相覆盖，也避免把测试数据写入文件名。
    directory = settings.run_directory() / folder
    directory.mkdir(exist_ok=True)
    return directory / f"{uuid4().hex}.{suffix}"


def attach_screenshot(target: Locator | Page, name: str) -> None:
    """用例可截取指定控件。失败时可传入整个页面。"""
    shot = _artifact("screenshots", "png")
    target.screenshot(path=shot, timeout=3000)
    get_logger().info("%s %s", name, shot)
    allure.attach.file(str(shot), name, allure.attachment_type.PNG)


def save_failure(page: Page) -> None:
    """截图和操作轨迹各自尝试保存，取证异常不得覆盖用例异常。"""
    logger = get_logger()
    try:
        attach_screenshot(page, "失败页面")
    except Exception:
        logger.exception("失败截图保存异常")

    if settings.SAVE_TRACE:
        try:
            trace = _artifact("traces", "zip")
            page.context.tracing.stop(path=trace)
            logger.info("操作轨迹 %s", trace)
            print(f'python -m playwright show-trace "{trace}"')
        except Exception:
            logger.exception("操作轨迹保存异常")
