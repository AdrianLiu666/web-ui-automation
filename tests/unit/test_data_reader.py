"""只用临时 YAML 文件验证重复字段，不打开浏览器。"""

from pathlib import Path
from tempfile import TemporaryDirectory

import pytest

from utils.data_reader import read_search_cases


@pytest.mark.parametrize(
    "row, line",
    [
        ("- keyword: hidden-one\n  'keyword': hidden-two\n  submit: click\n  expected_text: 标题", 3),
        ("- {keyword: hidden-one, submit: click, submit: enter, expected_text: 标题}", 2),
        ("- keyword: hidden-one\n  submit: click\n  expected_text: 标题\n  expected_text: 新标题", 5),
    ],
    ids=["keyword", "submit", "expected_text"],
)
def test_duplicate_field_rejects_entire_batch(row, line):
    # 第一组有效，第二组重复。只提示文件和行号，不泄露内容或返回部分数据。
    with TemporaryDirectory() as folder:
        path = Path(folder) / "search.yaml"
        path.write_text(
            "- {keyword: playwright, submit: click, expected_text: Playwright}\n" + row,
            encoding="utf-8",
        )
        with pytest.raises(ValueError) as error:
            read_search_cases(path)
        assert str(error.value) == f"search.yaml 第 {line} 行字段重复"
