"""在百度首页用 CSS、XPath 和角色定位控件。只输入一次，不提交查询。"""

from playwright.sync_api import expect, sync_playwright


def main() -> None:
    with (
        sync_playwright() as pw,
        pw.chromium.launch(headless=False) as browser,
        browser.new_context(locale="zh-CN") as context,
    ):
        page = context.new_page()
        page.goto("https://www.baidu.com/", wait_until="domcontentloaded")
        if "安全验证" in page.title():
            raise SystemExit("百度要求安全验证，停止练习")

        # CSS 中 # 表示 ID。逗号连接两种布局，:visible 分别排除隐藏控件。
        box = page.locator("textarea#chat-textarea:visible, input#kw:visible")
        # 等到恰好有一个可见搜索框，避免用 first 掩盖两个候选同时可见的问题。
        expect(box).to_have_count(1, timeout=15000)
        print("当前搜索框的 ID", box.get_attribute("id"))

        # XPath 中 @id 读取 ID 属性，| 合并两个候选集合。
        # 用 CSS 定位的 box 输入一次，再从 XPath 定位的控件读取同一份回显。
        xpath_box = page.locator(
            'xpath=//textarea[@id="chat-textarea"] | //input[@id="kw"]'
        ).filter(visible=True)
        box.fill("playwright")
        expect(xpath_box).to_have_value("playwright")

        # 按角色和可访问名称定位按钮。这里只检查它可见，不点击。
        button = page.get_by_role("button", name="百度一下", exact=True)
        expect(button).to_be_visible()
        print("已通过 XPath 核对输入值，并找到“百度一下”按钮")

        # 其他表单如果有稳定的关联标签或测试标识，可用 get_by_label 或 get_by_test_id。
        # 百度首页的提示语可能变化，先检查实际的 DOM，再决定是否用 get_by_placeholder。


if __name__ == "__main__":
    main()
