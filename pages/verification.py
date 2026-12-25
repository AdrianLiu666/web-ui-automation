"""识别百度的安全验证页。是否跳过用例由测试层决定。"""

from urllib.parse import urlsplit

from playwright.sync_api import Error, Page


def is_verification_url(url: str) -> bool:
    """百度可能先跳转到验证页，再返回原搜索地址。仅比较主机名和路径。"""
    address = urlsplit(url)
    return (
        address.hostname == "bioc-static.cdn.bcebos.com" and address.path == "/pages/ds_svcp.html"
    )


def is_verification_page(page: Page) -> bool:
    if is_verification_url(page.url):
        return True

    try:
        if page.title().strip() in {"百度安全验证", "安全验证码-独立验证"}:
            return True

        # 普通搜索结果或下拉建议也可能叫“百度安全验证”。仅检查可见对话框，
        # 逐个读取当前可见文本，避免隐藏的提示或第一个无关弹窗干扰判断。
        dialogs = page.locator('dialog, [role="dialog"], [role="alertdialog"]')
        for text in dialogs.filter(visible=True).all_inner_texts():
            if any(line.strip() == "百度安全验证" for line in text.splitlines()):
                return True
        return False
    except Error:
        # 导航过程中 DOM 可能暂时不可用。没有明确的验证信号时保留原测试结果。
        return False
