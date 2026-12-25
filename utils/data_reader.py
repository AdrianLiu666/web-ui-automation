"""读取并检查 YAML 数据。错误信息只指明文件和位置，避免将原始数据写入报告。"""

from pathlib import Path

import yaml


class _CaseLoader(yaml.SafeLoader):
    """沿用 PyYAML 的安全解析规则，禁止同一组内重复填写字段。"""

    def construct_mapping(self, node, deep=False):
        row = super().construct_mapping(node, deep=deep)
        # 字典比原始键值对少，说明有字段被覆盖。回到原始节点定位重复行。
        if len(row) != len(node.value):
            seen = set()
            for key_node, _ in node.value:
                key = self.construct_object(key_node, deep=deep)
                if key in seen:
                    mark = key_node.start_mark
                    raise ValueError(f"{Path(mark.name).name} 第 {mark.line + 1} 行字段重复")
                seen.add(key)
        return row


def read_cases(path: Path, *fields: str) -> list[dict[str, str]]:
    """读取非空列表，每组数据的指定字段都应为非空字符串。"""
    try:
        with path.open(encoding="utf-8") as stream:
            rows = yaml.load(stream, Loader=_CaseLoader)
    except (OSError, UnicodeError):
        raise ValueError(f"无法读取 {path.name}，请检查文件路径和 UTF-8 编码") from None
    except yaml.YAMLError as error:
        mark = getattr(error, "problem_mark", None)
        line = f"第 {mark.line + 1} 行附近" if mark else ""
        raise ValueError(f"{path.name} {line}的 YAML 格式有误") from None

    if not isinstance(rows, list) or not rows:
        raise ValueError(f"{path.name} 应至少包含一组用例数据")

    for number, row in enumerate(rows, start=1):
        if not isinstance(row, dict):
            raise TypeError(f"{path.name} 第 {number} 组应为键值对")
        for field in fields:
            value = row.get(field)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{path.name} 第 {number} 组缺少有效的 {field}")
    return rows


def read_search_cases(path: Path) -> list[dict[str, str]]:
    """先校验全部数据，再生成用例。相同关键词可以分别练习点击和回车。"""
    fields = ("keyword", "submit", "expected_text")
    rows = read_cases(path, *fields)
    seen = set()
    for number, row in enumerate(rows, start=1):
        if set(row) != set(fields):
            raise ValueError(f"{path.name} 第 {number} 组仅允许 keyword、submit 和 expected_text")
        if row["submit"] not in ("click", "enter"):
            raise ValueError(f"{path.name} 第 {number} 组的 submit 只支持 click 或 enter")
        key = (row["keyword"], row["submit"])
        if key in seen:
            raise ValueError(f"{path.name} 第 {number} 组的关键词和提交方式与前面重复")
        seen.add(key)
    return rows
