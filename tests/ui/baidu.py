"""百度用例的共同前置条件和阻塞处理。"""

from collections.abc import Iterator
from contextlib import contextmanager

import allure
import pytest
from playwright.sync_api import Error, Frame

from config.settings import BROWSER
from core.browser import browser_page
from pages.home_page import HomePage
from pages.verification import is_verification_page, is_verification_url
from utils.logger import get_logger

# 本项目按顺序执行。只有当前 pytest 批次共享这个标记，不保存到磁盘。
_blocked = False


def reset_access() -> None:
    """同一 Python 进程再次运行 pytest 时，允许重新检查首页。"""
    global _blocked
    _blocked = False


@contextmanager
def baidu_home() -> Iterator[HomePage]:
    """每条用例从独立的百度首页开始，验证阻塞时停止，不重复提交。"""
    allure.dynamic.parent_suite("百度搜索")
    allure.dynamic.suite(BROWSER)
    if _blocked:
        pytest.skip("本批次已遇到百度安全验证，未再打开浏览器")

    with browser_page() as page:
        # 有时验证页一闪而过。仅记录主页面是否跳转过，不保存带参数的网址。
        verification_seen = False

        def observe_navigation(frame: Frame) -> None:
            nonlocal verification_seen
            if frame == page.main_frame and is_verification_url(frame.url):
                verification_seen = True

        def check_access() -> None:
            global _blocked
            if verification_seen or is_verification_page(page):
                _blocked = True
                reason = "百度要求安全验证，未完成当前场景"
                get_logger().warning(reason)
                pytest.skip(reason)

        page.on("framenavigated", observe_navigation)
        try:
            with allure.step("打开百度首页"):
                home = HomePage(page)
                home.open()
                check_access()
            yield home
            check_access()
        except (AssertionError, Error):
            # 只有确认遇到安全验证时才跳过。普通超时和定位错误仍标记为失败。
            check_access()
            raise
