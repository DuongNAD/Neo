import json

import pytest

from neo_timeline import keep


def test_an_interrupted_write_leaves_the_old_file_whole(tmp_path):
    path = tmp_path / "sau" / "a.json"
    keep.save(path, {"giá": 1})
    with pytest.raises(TypeError):
        keep.save(path, {"giá": object()})  # hỏng giữa chừng
    assert keep.load(path) == {"giá": 1} and [p.name for p in path.parent.iterdir()] == ["a.json"]


@pytest.mark.parametrize("broken", [b'{"gi\xc3', b'{"a": [1, 2', b""])
def test_a_broken_file_counts_as_missing_and_is_put_aside(tmp_path, broken):
    path = tmp_path / "a.json"
    path.write_bytes(broken)
    assert keep.load(path, {}) == {} and not path.exists() and (tmp_path / "a.json.hong").read_bytes() == broken
    keep.save(path, [1])
    assert json.loads(path.read_text(encoding="utf-8")) == [1]
