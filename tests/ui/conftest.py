"""pytest 每批运行时自动加载的 UI 测试配置。"""

from tests.ui.baidu import reset_access


def pytest_configure() -> None:
    # 新批次开始时清除上次的验证标记。同批次内是否跳过后续用例由 baidu_home 判断。
    reset_access()
