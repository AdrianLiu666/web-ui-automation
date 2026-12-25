"""百度首页的定位器和组合操作。用例可直接使用原生 Locator。"""

from typing import Literal

from playwright.sync_api import Page

from config.settings import BAIDU_URL
from pages.result_page import ResultPage


class HomePage:
    def __init__(self, page: Page):
        self.page = page
        # 新版首页使用 textarea，传统页面使用 input。只定位当前可见的搜索框。
        self.search_box = page.locator("textarea#chat-textarea:visible, input#kw:visible")
        self.search_button = page.get_by_role("button", name="百度一下", exact=True)

    def open(self) -> None:
        """打开首页。后续操作和断言会等待对应元素就绪。"""
        self.page.goto(BAIDU_URL, wait_until="domcontentloaded")

    def search(self, keyword: str, submit: Literal["click", "enter"] = "click") -> ResultPage:
        """输入关键词，再按指定方式提交一次。只测试输入时直接用 search_box.fill。"""
        if submit not in ("click", "enter"):
            raise ValueError("submit 只支持 click 或 enter")

        self.search_box.fill(keyword)
        if submit == "enter":
            self.search_box.press("Enter")
        else:
            self.search_button.click()

        # 同一标签页切换到结果页，用例再用 expect 等待并检查实际结果。
        return ResultPage(self.page)
