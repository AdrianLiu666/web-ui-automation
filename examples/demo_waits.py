"""分清等待控件出现、执行输入和验证回显三个时机。"""

from playwright.sync_api import expect, sync_playwright


def main() -> None:
    with (
        sync_playwright() as pw,
        pw.chromium.launch(headless=False) as browser,
        browser.new_context(locale="zh-CN") as context,
    ):
        page = context.new_page()
        # 文档已解析时，动态创建的搜索框可能仍未出现。
        page.goto("https://www.baidu.com/", wait_until="domcontentloaded")
        if "安全验证" in page.title():
            raise SystemExit("百度要求安全验证，停止练习")
        box = page.locator("textarea#chat-textarea:visible, input#kw:visible")

        # 1. 显式等待。最多等 15 秒，搜索框一出现且可见就继续，此时它仍可能只读。
        box.wait_for(state="visible", timeout=15000)
        print("搜索框已经可见")

        # 2. 操作自动等待。只需填写时可以直接调用 fill，省略上面的 wait_for。
        #    即使已经可见，仍要等控件已启用、可编辑且不在禁止交互的 inert 区域。
        box.fill("playwright", timeout=15000)
        print("已经执行填写")

        # 3. 断言重试。这里的 5 秒只约束这次回显检查，超时仍不匹配才失败。
        expect(box).to_have_value("playwright", timeout=5000)
        print("已核对搜索框回显，未提交搜索")


if __name__ == "__main__":
    main()
