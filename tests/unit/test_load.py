from pathlib import Path

import pytest

from data_quality_testing.load import SourceSchemaError, read_rows

COLUMNS = ("id", "name")


def write(tmp_path: Path, content: str) -> Path:
    path = tmp_path / "source.csv"
    path.write_text(content, encoding="utf-8")
    return path


def test_values_are_kept_as_written(tmp_path: Path) -> None:
    path = write(tmp_path, 'id,name\n007,"  Smith, Jo  "\n2,\n')
    assert read_rows(path, COLUMNS) == [["007", "  Smith, Jo  "], ["2", ""]]


@pytest.mark.parametrize(
    "content",
    ["", "id,title\n1,a\n", "name,id\na,1\n", "id,name\n1\n", "id,name\n1,a,extra\n"],
    ids=["empty", "renamed", "reordered", "short-record", "long-record"],
)
def test_unexpected_shape_is_refused(tmp_path: Path, content: str) -> None:
    with pytest.raises(SourceSchemaError):
        read_rows(write(tmp_path, content), COLUMNS)


@pytest.mark.parametrize(
    ("header", "message"),
    [
        ("id,title", r"missing columns \['name'\], unexpected columns \['title'\]"),
        ("id,name,age", r"unexpected columns \['age'\]"),
        ("id", r"missing columns \['name'\]"),
        ("name,id", "columns reordered or repeated"),
    ],
)
def test_schema_change_is_named(tmp_path: Path, header: str, message: str) -> None:
    with pytest.raises(SourceSchemaError, match=message):
        read_rows(write(tmp_path, header + "\n"), COLUMNS)
