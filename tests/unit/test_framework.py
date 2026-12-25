"""框架自检。独立于业务用例，不启动浏览器，也不访问百度。"""

import os
from contextlib import nullcontext
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

import pytest

from config import settings
from pages.home_page import HomePage
from pages.verification import is_verification_page
from run import generate_report
from tests.ui import baidu
from utils.data_reader import read_cases, read_search_cases


def test_search_data():
    path = settings.ROOT / "data" / "search.yaml"
    assert read_search_cases(path)


@pytest.mark.parametrize(
    "content, reason",
    [
        ("[]", "至少包含一组"),
        ("- Playwright", "第 1 组应为键值对"),
        ("- keyword: '  '", "keyword"),
        ("- keyword: 123", "keyword"),
        ("- keyword: pytest", "expected_text"),
    ],
)
def test_bad_search_data(content, reason):
    with TemporaryDirectory() as folder:
        path = Path(folder) / "数据.yaml"
        path.write_text(content, encoding="utf-8")
        with pytest.raises((ValueError, TypeError), match=reason):
            read_cases(path, "keyword", "expected_text")


def test_switch_values():
    with patch.dict(os.environ, {"SHOW_BROWSER": "0"}):
        assert settings.read_switch("SHOW_BROWSER") is False
        os.environ["SHOW_BROWSER"] = "1"
        assert settings.read_switch("SHOW_BROWSER") is True
        os.environ["SHOW_BROWSER"] = "false"
        with pytest.raises(ValueError, match="SHOW_BROWSER"):
            settings.read_switch("SHOW_BROWSER")


def test_open_home():
    page = Mock()
    HomePage(page).open()
    page.goto.assert_called_once()
    assert page.goto.call_args.args[0] == settings.BAIDU_URL


@pytest.mark.parametrize("submit", ["click", "enter"])
def test_submit_once(submit):
    # 模拟页面对象，检查一次搜索只触发一种提交动作。
    home = HomePage(Mock())
    results = home.search("playwright", submit)
    assert results.page is home.page
    home.search_box.fill.assert_called_once_with("playwright")
    if submit == "click":
        home.search_button.click.assert_called_once_with()
        home.search_box.press.assert_not_called()
    else:
        home.search_box.press.assert_called_once_with("Enter")
        home.search_button.click.assert_not_called()


def test_invalid_action():
    home = HomePage(Mock())
    with pytest.raises(ValueError):
        home.search("playwright", "unknown")
    home.search_box.fill.assert_not_called()
    home.search_button.click.assert_not_called()
    home.search_box.press.assert_not_called()


@pytest.mark.parametrize(
    "url, title, dialogs, expected",
    [
        ("https://bioc-static.cdn.bcebos.com/pages/ds_svcp.html", "", [], True),
        (settings.BAIDU_URL, "百度安全验证", [], True),
        (settings.BAIDU_URL, "安全验证码-独立验证", [], True),
        (settings.BAIDU_URL, "", ["普通提示", "百度安全验证\n请完成验证"], True),
        (settings.BAIDU_URL, "页面加载失败", [], False),
        (settings.BAIDU_URL, "百度安全验证_百度搜索", ["查看百度安全验证说明"], False),
    ],
)
def test_verification_page(url, title, dialogs, expected):
    # 搜索结果正文也可能恰好出现同名文字，只有明确的验证信号才能跳过用例。
    page = Mock(url=url)
    page.title.return_value = title
    page.get_by_text.return_value.first.is_visible.return_value = True
    page.locator.return_value.filter.return_value.all_inner_texts.return_value = dialogs
    assert is_verification_page(page) is expected


def test_verification_stops_only_this_run():
    """首次遇到验证后，本批次不再打开百度。新批次应能正常执行。"""
    page = Mock(url=settings.BAIDU_URL)
    page.title.return_value = "百度安全验证"
    page.locator.return_value.filter.return_value.all_inner_texts.return_value = []
    with (
        patch.object(baidu, "_blocked", False),
        patch.object(baidu, "browser_page", return_value=nullcontext(page)) as start,
        patch.object(baidu, "get_logger"),
    ):
        for _ in range(2):
            with pytest.raises(pytest.skip.Exception, match="安全验证"):
                with baidu.baidu_home():
                    pytest.fail("遇到验证时不应继续操作页面")
        start.assert_called_once()
        page.goto.assert_called_once()

        baidu.reset_access()
        page.title.return_value = "百度一下，你就知道"
        with baidu.baidu_home() as home:
            assert home.page is page
        assert start.call_count == 2


def test_missing_report_cli():
    # 临时指向空环境，确保缺少 Allure CLI 时不会显示假报告地址。
    with (
        TemporaryDirectory() as folder,
        patch("sys.prefix", folder),
        patch("shutil.which", return_value=None),
    ):
        assert generate_report(Path(folder) / "allure-results") is False


@pytest.mark.parametrize(
    "extra_row, reason",
    [
        ("- {keyword: playwright, submit: click, expected_text: 其他标题}", "重复"),
        ("- {keyword: playwright, submit: other, expected_text: Playwright}", "submit"),
        ("- {keyword: pytest, submit: enter, expected_text: pytest, extra: 多余字段}", "仅允许"),
        ("- [未闭合的列表", "YAML 格式有误"),
    ],
)
def test_reject_invalid_search_batch(extra_row, reason):
    """第二组有误时不返回第一组，防止只执行半批真实查询。"""
    with TemporaryDirectory() as folder:
        path = Path(folder) / "search.yaml"
        path.write_text(
            "- {keyword: playwright, submit: click, expected_text: Playwright}\n" + extra_row,
            encoding="utf-8",
        )
        with pytest.raises(ValueError, match=reason) as error:
            read_search_cases(path)
        assert extra_row not in str(error.value)


def test_same_keyword_with_different_actions():
    with TemporaryDirectory() as folder:
        path = Path(folder) / "search.yaml"
        path.write_text(
            "- {keyword: playwright, submit: click, expected_text: Playwright}\n"
            "- {keyword: playwright, submit: enter, expected_text: Playwright}\n",
            encoding="utf-8",
        )
        rows = read_search_cases(path)
        assert [row["submit"] for row in rows] == ["click", "enter"]
