"""创建独立的浏览器环境。用例结束时由 with 关闭页面、上下文和浏览器。"""

import os
from collections.abc import Iterator
from contextlib import contextmanager

from playwright.sync_api import Page, expect, sync_playwright

from config import settings
from core.evidence import save_failure
from utils.logger import get_logger


@contextmanager
def browser_page() -> Iterator[Page]:
    """每条用例独立创建上下文，避免继承个人浏览器或上一条用例的登录状态。"""
    logger = get_logger()
    node = os.getenv("PYTEST_CURRENT_TEST", "直接调用").removesuffix(" (call)")
    logger.info("开始 %s %s", settings.BROWSER, node)

    with sync_playwright() as pw:
        engine = getattr(pw, settings.BROWSER)
        with (
            engine.launch(headless=not settings.SHOW_BROWSER) as browser,
            browser.new_context(locale="zh-CN") as context,
        ):
            # 元素操作和 expect 断言有各自的超时设置。
            context.set_default_timeout(settings.TIMEOUT_MS)
            expect.set_options(timeout=settings.TIMEOUT_MS)
            page = context.new_page()
            if settings.SAVE_TRACE:
                context.tracing.start(screenshots=True, snapshots=True)

            try:
                # 交给用例执行页面操作。退出 with 之前仍能对失败页面取证。
                yield page
            except Exception as error:
                logger.error("失败 %s %s", node, type(error).__name__)
                save_failure(page)
                raise
            else:
                if settings.SAVE_TRACE:
                    context.tracing.stop()
                logger.info("完成 %s", node)
