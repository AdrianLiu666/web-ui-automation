"""对比 print、Python assert 和 Playwright expect，检查输入和清空两个状态。"""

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

        box = page.locator("textarea#chat-textarea:visible, input#kw:visible")
        button = page.get_by_role("button", name="百度一下", exact=True)
        expect(box).to_be_editable(timeout=15000)
        expect(button).to_be_visible()
        expect(button).to_be_enabled()

        # 先填写，再读一次。print 只输出读到的内容，不会判断对错。
        box.fill("playwright")
        value = box.input_value()
        print("搜索框实际值", value)

        # assert 只比较这次读取的值。若不相等，脚本会在这里失败，后面不会执行清空。
        assert value == "playwright", f"输入框回显不符，实际值为 {value!r}"

        # value 仍是清空前读到的字符串。把定位器 box 交给 expect，才能重新读取当前值。
        # 若第一次检查时还没清空，to_have_value 会重试，直到匹配或超时。
        box.clear()
        expect(box).to_have_value("")
        expect(page).to_have_url("https://www.baidu.com/")
        print("已核对输入值、清空结果和首页地址，未提交查询")


if __name__ == "__main__":
    main()
