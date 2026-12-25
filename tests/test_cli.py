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
