"""可选查询。默认排除提交操作，使用 pytest 参数 -m search 单独选择。"""

import re

import allure
import pytest
from playwright.sync_api import expect

from config.settings import ROOT
from tests.ui.baidu import baidu_home
from utils.data_reader import read_search_cases


def search_parameters():
    """每组数据生成一个测试节点。仅在选择搜索场景时报告数据错误。"""
    try:
        rows = read_search_cases(ROOT / "data" / "search.yaml")
        return [pytest.param(row, id=f"{row['keyword']}-{row['submit']}") for row in rows]
    except (ValueError, TypeError) as error:
        # pytest 先收集再按标记筛选，不能让可选数据文件影响默认的首页用例。
        return [pytest.param(error, id="检查-search.yaml")]


@pytest.mark.search
@pytest.mark.parametrize("case", search_parameters())
@allure.feature("搜索结果")
@allure.sub_suite("提交搜索")
def test_search_result(case):
    if isinstance(case, Exception):
        pytest.fail(f"请检查 data/search.yaml，{case}", pytrace=False)

    keyword = case["keyword"]
    submit = case["submit"]
    expected_text = case["expected_text"]
    allure.dynamic.title(f"搜索 {keyword}，检查结果标题（{submit}）")

    with baidu_home() as home:
        with allure.step(f"输入 {keyword} 并提交一次查询"):
            results = home.search(keyword, submit=submit)

        with allure.step("检查结果页地址和页标题"):
            expect(results.page).to_have_url(re.compile(r"^https://www\.baidu\.com/s\?"))
            expect(results.page).to_have_title(re.compile(re.escape(keyword), re.IGNORECASE))

        with allure.step(f"核对可见的搜索结果标题包含 {expected_text}"):
            # 按普通文本匹配，避免关键词中的点号、括号等被当成正则语法。
            pattern = re.compile(re.escape(expected_text), re.IGNORECASE)
            # 列表中只给一个预期，任一标题命中即可。用渲染文本排除隐藏子节点。
            expect(results.visible_headings).to_contain_text([pattern], use_inner_text=True)
