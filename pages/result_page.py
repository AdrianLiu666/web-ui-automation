"""百度搜索结果会动态变化，只在结果区域内查找相关标题。"""

from playwright.sync_api import Page


class ResultPage:
    def __init__(self, page: Page):
        self.page = page
        # 只取主结果区的可见标题，排除下拉建议、侧栏与隐藏的整条结果。
        self.visible_headings = page.locator("#content_left h3").filter(visible=True)
