# Web UI Automation

用 Python 3.12、Playwright、pytest 和 Allure 练习 Web UI 自动化。示例直接打开[百度首页](https://www.baidu.com/)，输入小写 `playwright`，检查输入框的实际值。默认用例还会清空输入框，**不会提交搜索**。

已装好环境时，可在 PyCharm 直接运行 [examples/demo_search.py](examples/demo_search.py)。想看同一场景如何写成自动化用例，可对照 [tests/ui/test_home.py](tests/ui/test_home.py)。

## 首次运行

在包含 `pytest.ini` 的项目根目录打开终端。PyCharm 用户选择项目的 `.venv` 解释器即可。已有虚拟环境时只需激活，无需重复创建。

**macOS / Linux**

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

安装依赖和 Chromium。原生脚本与 UI 用例都需要联网访问百度。只阅读代码或运行框架自检时，安装 Python 依赖即可。

```bash
python -m pip install -r requirements.txt
python -m playwright install chromium
```

### 第一步，运行原生脚本

```bash
python examples/demo_search.py
```

脚本启动可见的 Chromium，打开百度，输入 `playwright` 并验证回显。它在终端打印页标题、实际输入值和本次截图位置 `reports/demo-…/keyword.png`，然后关闭浏览器。脚本不清空、不提交。每次截图单独存放，未看到本次保存提示时请勿拿旧图作为证据。

#### 课堂演示怎么选

按主题选一个脚本，在项目根目录用 `python` 直接运行。`pytest` 默认只收集 `tests/ui/` 下的用例。若单独下载了示例，请将它放回 `examples/`，这样截图会保存在项目的 `reports/` 目录中。

这五个示例都打开真实百度首页，输入小写 `playwright`，不提交搜索。脚本只在打开首页时检查安全验证标题，若后续出现验证，请手动停止。

| 主题 | 运行命令 | 观察重点 |
|---|---|---|
| [Selenium 对照](examples/demo_selenium.py)（选学） | `python examples/demo_selenium.py` | 显式等待搜索框可见且启用，清空后输入，读取一次实际值并比较 |
| [元素定位](examples/demo_locators.py) | `python examples/demo_locators.py` | 用 CSS 定位并输入，用 XPath 核对回显，按角色和名称找按钮 |
| [常用操作](examples/demo_actions.py) | `python examples/demo_actions.py` | 删除末尾的 `t`，检查 `playwrigh`，补回 `t` 后截图，再清空 |
| [等待机制](examples/demo_waits.py) | `python examples/demo_waits.py` | 对照 `wait_for` 等待可见、`fill` 自动等待可填写和 `expect` 重试检查回显 |
| [断言](examples/demo_assertions.py) | `python examples/demo_assertions.py` | 用 `print` 输出、`assert` 比较已读的值，再用 `expect` 检查清空结果和首页地址 |

只有 Selenium 示例需要本机 Chrome 和额外依赖。首次运行时 Selenium Manager 可能需要联网获取匹配的 ChromeDriver。Playwright 示例与 pytest 用例无需安装 Selenium。

```bash
python -m pip install -r requirements-examples.txt
python examples/demo_selenium.py
```

### 第二步，查看 POM 写法

页面对象模式（Page Object Model，POM）把定位器和页面操作放在一起，用例负责检查结果。下面是首页用例的精简版，省略了 Allure 步骤和截图。`baidu_home()` 会在独立的浏览器上下文中打开百度首页。

```python
from playwright.sync_api import expect
from config.settings import BAIDU_URL
from tests.ui.baidu import baidu_home


def test_keyword_input():
    with baidu_home() as home:
        home.search_box.fill("playwright")
        expect(home.search_box).to_have_value("playwright")
        home.search_box.clear()
        expect(home.search_box).to_have_value("")
        expect(home.page).to_have_url(BAIDU_URL)
```

- [HomePage](pages/home_page.py) 集中维护搜索框和按钮。首页可能显示 `textarea` 或 `input`，定位器只匹配可见的输入框。
- 验证输入时直接使用 Playwright 的 `fill()`、`clear()` 和 `expect()`。只有需要提交时才调用 `home.search("playwright")`。
- `search()` 在同一个标签页中提交一次查询，返回 [ResultPage](pages/result_page.py)。结果用例同时检查地址、页标题和主结果区的可见标题。`use_inner_text=True` 用渲染文字核对关键词，排除藏在 `hidden` 子节点里的文字。任一标题命中即可，排名不固定。
- [测试前置处理](tests/ui/baidu.py) 负责打开首页和识别安全验证。[浏览器管理](core/browser.py) 为实际运行的每条用例创建独立的浏览器上下文，结束时关闭资源。用例之间不复用 Cookie 或登录状态。同一批次一旦遇到安全验证，后续百度用例会跳过。

### 第三步，按场景选择用例

| 目的 | 命令 | 使用仓库初始数据时 |
| --- | --- | --- |
| 仅查看默认用例 | `python -m pytest --collect-only -q` | 选中 2 条，不启动浏览器 |
| 检查首页控件、输入和清空 | `python -m pytest -q` | 执行 2 条，排除提交查询的用例 |
| 按标记执行首页用例 | `python -m pytest -q -m smoke` | 执行 2 条 |
| 仅验证输入和清空 | `python -m pytest -q -k keyword_input` | 执行 1 条 |
| 按节点运行单条用例 | `python -m pytest -q tests/ui/test_home.py::test_home_ready` | 仅检查首页地址、标题和控件 |
| 仅查看可选搜索用例 | `python -m pytest -q -m search --collect-only` | 选中 1 条，不启动浏览器 |
| 检查框架自身逻辑 | `python -m pytest -q tests/unit` | 不启动浏览器，不访问百度 |

[pytest.ini](pytest.ini) 默认筛选 `not search`。看到 `1 deselected` 表示一条查询用例未被选中。`-m` 会替换默认标记筛选条件，使用自定义表达式时请留意所选范围。

## 可选练习，提交真实搜索

以下命令按 [data/search.yaml](data/search.yaml) 中的每组参数向百度提交一次查询。**请只使用公开关键词**。关键词会发送给百度，也会出现在测试节点名称、日志和 Allure 报告中。

```bash
python -m pytest -q -m search
```

在 PyCharm 中右键运行 [test_search.py](tests/ui/test_search.py) 时，也需要在 pytest 运行配置的附加参数中填入 `-m search`。只指定文件名仍会沿用默认筛选条件。

| YAML 字段 | 示例 | 含义 |
| --- | --- | --- |
| `keyword` | `playwright` | 实际输入的公开关键词 |
| `submit` | `click` | `click` 点击“百度一下”，`enter` 在搜索框按回车 |
| `expected_text` | `Playwright` | 至少一个可见的结果标题包含该文本，忽略英文大小写 |

[数据读取模块](utils/data_reader.py) 会在打开浏览器前检查全部搜索数据。每组只允许上表的三个字段，各写一次，值均为非空字符串。重复字段会提示文件名和行号。相同关键词可以分别练习点击和回车，同一关键词与提交方式的组合不能重复。如果任一组有误，整批查询不会发出，默认首页用例仍可运行。

框架识别到验证页地址、专用标题或可见验证弹窗时，当前用例标记为 `skipped`。同一批次串行运行的后续百度用例会在启动浏览器前跳过。下次独立运行时重置标记。搜索结果里出现同名文字不会触发跳过。遇验证请记录受阻，不反复尝试。普通网络错误、定位错误和断言失败保留原错误。

## 目录与职责

```text
web-ui-automation/
├── examples/                   5 个原生 Playwright 示例和 1 个 Selenium 对照示例
├── pages/
│   ├── home_page.py            首页定位与提交搜索
│   ├── result_page.py          主结果区标题定位
│   └── verification.py         百度安全验证页识别
├── tests/
│   ├── ui/conftest.py          每批 pytest 运行开始时重置验证标记
│   ├── ui/baidu.py             UI 用例共同的前置条件和阻塞处理
│   ├── ui/test_home.py         首页与关键词输入
│   ├── ui/test_search.py       可选的提交与结果验证
│   └── unit/                   框架自检
├── core/
│   ├── browser.py              浏览器、上下文和页面的生命周期
│   └── evidence.py             截图、Allure 附件和失败轨迹
├── config/settings.py          浏览器、地址、超时和输出目录
├── data/search.yaml            参数化搜索数据
├── utils/                      读取数据和记录日志
├── run.py                      可选的 Allure 报告入口
├── pytest.ini                  用例收集与标记筛选
├── requirements.txt            Python 依赖
├── requirements-examples.txt   Selenium 选学依赖
└── reports/                    运行时生成，已忽略
```

## 浏览器配置

下列环境变量仅用于框架用例，可在 PyCharm 运行配置或终端中设置，取值见 [config/settings.py](config/settings.py)。没有桌面环境时，可设置 `SHOW_BROWSER=0`。

`examples/` 下的脚本都需要桌面环境。五个 Playwright 脚本启动配套的 Chromium，Selenium 对照脚本启动本机 Chrome。

| 变量 | 默认值 | 用途 |
| --- | --- | --- |
| `UI_BROWSER` | `chromium` | 也可选择 `firefox` 或 `webkit`，首次使用前执行 `python -m playwright install firefox webkit` |
| `SHOW_BROWSER` | `1` | 设为 `0` 后使用无头模式 |
| `UI_TIMEOUT_MS` | `15000` | 元素操作、导航和 Playwright 断言的等待上限，单位为毫秒 |
| `SAVE_TRACE` | `0` | 设为 `1` 后记录操作轨迹，仅失败时导出到本机 |

## Allure 和失败排查

直接执行 `python -m pytest` 即可运行测试。[run.py](run.py) 也会执行用例并保存结果。需要报告时直接选下面一种方式，避免重复访问百度。

仅保存原始结果时，Python 依赖中的 `allure-pytest` 已足够。

```bash
python run.py --results-only -q
```

要生成可双击打开的单文件报告，请准备 Java 和 Allure 2 命令行工具。若已有 Java、Node.js 和 npm，可在已激活的虚拟环境中运行下列命令。安装位置跟随当前解释器，复用其他目录的虚拟环境也适用。

```bash
java -version
npm install --prefix "$(python -c 'import sys; print(sys.prefix)')" --no-save --no-package-lock allure-commandline@2.46.2
python run.py -q
```

默认执行两条首页用例。打开终端打印的 `allure-report/index.html`，在输入步骤中查看搜索框回显。只排查输入和清空时可用 `python run.py -q -k keyword_input`。

框架按执行批次将下列文件保存到 `reports/run-…/`。独立示例的截图分别保存在 `reports/demo-…/` 和 `reports/actions-…/` 下。

| 文件 | 使用场景 |
| --- | --- |
| `logs/ui.log` | 按测试节点查找执行记录和截图位置 |
| `screenshots/*.png` | 查看搜索框回显和失败现场 |
| `traces/*.zip` | 启用 Trace 并发生失败时，按终端打印的 `python -m playwright show-trace` 命令查看 |
| `allure-results/` | `run.py` 生成的原始结果、附件和环境信息 |
| `allure-report/index.html` | Allure 2 生成的单文件 HTML 报告 |

失败时先查看出错的断言和截图，再根据需要查看 Trace。Allure 报告可能包含本机主机名和执行参数，截图和轨迹也可能含有真实页面内容或请求信息。`reports/`、`.idea/` 和 `.venv/` 已在 [.gitignore](.gitignore) 中排除。分享项目时请使用 Git 管理的源码，避免把本地工作目录整包上传。
