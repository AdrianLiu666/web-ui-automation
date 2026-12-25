"""原生 Playwright 写法。直接访问百度，输入 playwright 并验证回显。"""

from pathlib import Path
from tempfile import mkdtemp

from playwright.sync_api import expect, sync_playwright


def main() -> None:
    # 不依赖项目封装，便于逐行演示浏览器、上下文和页面的关系。
    with (
        sync_playwright() as pw,
        pw.chromium.launch(headless=False) as browser,
        browser.new_context(locale="zh-CN") as context,
    ):
        page = context.new_page()
        page.goto("https://www.baidu.com/", wait_until="domcontentloaded")
        if "安全验证" in page.title():
            raise SystemExit("百度要求安全验证，未检查输入框")

        # 百度桌面首页可能显示新版 textarea 或传统 input，只操作当前可见的一个。
        box = page.locator("textarea#chat-textarea:visible, input#kw:visible")
        expect(box).to_be_editable(timeout=15000)
        box.fill("playwright")
        expect(box).to_have_value("playwright")
        expect(page.get_by_role("button", name="百度一下", exact=True)).to_be_visible()

        # 每次成功输入后单独保存截图。只认本次终端打印的路径，避免误用旧图。
        reports = Path(__file__).resolve().parents[1] / "reports"
        reports.mkdir(exist_ok=True)
        shot = Path(mkdtemp(prefix="demo-", dir=reports)) / "keyword.png"
        box.screenshot(path=shot)
        print("当前页标题", page.title())
        print("搜索框实际值", box.input_value())
        print("输入验证通过，未提交搜索。截图已保存到", shot)


if __name__ == "__main__":
    main()
