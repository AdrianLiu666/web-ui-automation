"""演示聚焦、填写、按键、截图和清空。全程停留在百度首页。"""

from pathlib import Path
from tempfile import mkdtemp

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

        # 点击输入框使它获得焦点。点击“百度一下”或按回车会提交查询，这里都不执行。
        box = page.locator("textarea#chat-textarea:visible, input#kw:visible")
        box.click()
        expect(box).to_be_focused()
        box.fill("playwright")
        expect(box).to_have_value("playwright")

        # 把光标移到末尾，删除最后一个字母。先检查中间值，确认退格确实生效。
        box.press("End")
        box.press("Backspace")
        expect(box).to_have_value("playwrigh")
        # press_sequentially 在光标处逐键输入。保留前面的字母，只补回 t。
        box.press_sequentially("t")
        expect(box).to_have_value("playwright")

        # 每次运行只截取当前输入框，单独保存，避免与上一次的证据混淆。
        reports = Path(__file__).resolve().parents[1] / "reports"
        reports.mkdir(exist_ok=True)
        shot = Path(mkdtemp(prefix="actions-", dir=reports)) / "keyword.png"
        box.screenshot(path=shot)
        print("清空前的输入框截图", shot)

        box.clear()
        expect(box).to_have_value("")
        expect(page).to_have_url("https://www.baidu.com/")
        print("已清空输入框，当前地址为百度首页")


if __name__ == "__main__":
    main()
