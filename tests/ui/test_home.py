"""直接检查真实百度的首页控件和输入行为，两条用例均不提交搜索。"""

import allure
import pytest
from playwright.sync_api import expect

from config.settings import BAIDU_URL
from core.evidence import attach_screenshot
from tests.ui.baidu import baidu_home

pytestmark = [pytest.mark.smoke, allure.feature("百度首页"), allure.sub_suite("首页与输入")]


@allure.title("百度首页显示可编辑的搜索框和百度一下按钮")
def test_home_ready():
    with baidu_home() as home:
        with allure.step("核对首页地址和标题"):
            expect(home.page).to_have_url(BAIDU_URL)
            expect(home.page).to_have_title("百度一下，你就知道")
        with allure.step("核对搜索框和按钮状态"):
            expect(home.search_box).to_be_visible()
            expect(home.search_box).to_be_editable()
            expect(home.search_button).to_be_visible()
            expect(home.search_button).to_be_enabled()


@allure.title("在百度输入 playwright 并清空搜索框")
def test_keyword_input():
    with baidu_home() as home:
        # 本条用例要观察输入和清空两个状态，因此不调用会提交查询的 home.search()。
        with allure.step("输入小写 playwright 并核对回显"):
            home.search_box.fill("playwright")
            expect(home.search_box).to_have_value("playwright")
            attach_screenshot(home.search_box, "搜索框回显")
        with allure.step("清空搜索框，仍停留在首页"):
            home.search_box.clear()
            expect(home.search_box).to_have_value("")
            expect(home.page).to_have_url(BAIDU_URL)
