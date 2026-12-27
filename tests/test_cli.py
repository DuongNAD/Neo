import sys
from pathlib import Path

import pytest

from neo_timeline import cli
from neo_timeline.trip import read_case


def test_solve_without_places_says_what_to_run(monkeypatch, tmp_path, capsys):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", ["neo", "solve", "vu.toml"])
    with pytest.raises(SystemExit) as stop:
        cli.main()
    assert stop.value.code == 2
    assert "uv run neo fetch" in capsys.readouterr().err


def test_example_case_can_be_read():
    case = read_case(Path(__file__).parents[1] / "examples/hom_qua.toml")
    assert case.payment.groups((60_000,)) == [(4, 60_000)]
    assert [o["ten"] for o in case.observations] == ["ảnh chụp", "hàng quán"]


def test_chronicle_years_runs_through_the_command_line(monkeypatch, tmp_path, capsys):
    (tmp_path / "data").mkdir()
    (tmp_path / "data/quyen5.wikitext").write_text("", encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", ["neo", "chronicle", "years"])
    cli.main()
    assert "0 tiêu đề năm" in capsys.readouterr().out


def test_a_banned_site_is_cleaned_up_or_refused(monkeypatch, tmp_path, capsys):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "data").mkdir(), (tmp_path / "data" / "places_vn.txt").write_text("", encoding="utf-8"), (tmp_path / "vu").mkdir()
    banned = []

    def run(folder, day, candidates, data, ai, agents, say):
        banned.append(ai.blocked)
        ai.guess(0.1, "chưa biết giá"), setattr(ai, "cost", 0.1)
        return None, "báo cáo"

    monkeypatch.setattr("neo_timeline.record.run", run)
    monkeypatch.setattr(sys, "argv", ["neo", "investigate", "vu", "--chan", "https://www.Blog.vn/bai-goc", "--chan", "b.com"])
    cli.main()
    assert banned == [("blog.vn", "b.com")] and "0.10 USD theo giá API, trong đó 0.10 USD là ước tính vì chưa biết giá" in capsys.readouterr().out
    monkeypatch.setattr(sys, "argv", ["neo", "investigate", "vu", "--chan", "blog"])
    with pytest.raises(SystemExit):
        cli.main()
    assert len(banned) == 1 and "không phải tên miền" in capsys.readouterr().err  # gõ sai mà vẫn chạy thì vụ thử mù lộ đáp án
