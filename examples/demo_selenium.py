"""选学对照。用 Selenium 控制本机 Chrome，输入关键词并核对回显。"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


def main() -> None:
    # 请先安装 Chrome，并在当前虚拟环境安装 requirements-examples.txt。
    driver = webdriver.Chrome()
    try:
        driver.get("https://www.baidu.com/")
        if "安全验证" in driver.title:
            raise SystemExit("百度要求安全验证，停止练习")

        # 新版和传统首页的输入框 ID 不同。任一候选可见且已启用，等待就结束。
        # element_to_be_clickable 不检查只读属性。这里假设百度搜索框允许编辑。
        ready = EC.any_of(
            EC.element_to_be_clickable((By.ID, "chat-textarea")),
            EC.element_to_be_clickable((By.ID, "kw")),
        )
        box = WebDriverWait(driver, 15).until(ready)

        # any_of 返回第一个满足条件的元素。若同时显示两个输入框，先核实定位规则。
        candidates = driver.find_elements(By.CSS_SELECTOR, "textarea#chat-textarea, input#kw")
        visible = [element for element in candidates if element.is_displayed()]
        if visible != [box]:
            raise SystemExit("无法确定唯一可见的搜索框，请检查页面结构")

        # send_keys 在光标处输入。要替换旧值，先清空，再输入，不按回车。
        box.clear()
        box.send_keys("playwright")
        value = box.get_property("value")
        print("搜索框实际值", value)
        # 普通 assert 只比较刚才读到的值。需要等待回显时可以另写显式等待。
        assert value == "playwright", f"输入框回显不符，实际值为 {value!r}"
    finally:
        # 即使断言失败或遇到安全验证，也结束浏览器会话。
        driver.quit()


if __name__ == "__main__":
    main()
