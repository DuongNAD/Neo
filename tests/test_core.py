import pytest

from neo_timeline.core import Clue, Contradiction, infer, next_questions


def clue(name, fits, p_wrong=0.05):
    return Clue(name, name, fits.__getitem__, p_wrong)


def test_posterior_matches_bayes_by_hand():
    # Không pha loãng: 0.5*0.8 : 0.5*0.2 -> 80 : 20
    result = infer({"a": 1, "b": 1}, [clue("x", {"a": 0.8, "b": 0.2}, p_wrong=1e-12)])
    assert dict(result.ranking)["a"] == pytest.approx(0.8)


def test_certain_clue_excludes_and_names_itself():
    result = infer({"a": 1, "b": 1}, [clue("x", {"a": 1, "b": 0}, p_wrong=0)])
    assert result.excluded == {"b": "x"}
    assert result.ranking == [("a", 1.0)]


def test_uncertain_clue_never_excludes():
    result = infer({"a": 1, "b": 1}, [clue("x", {"a": 1, "b": 0}, p_wrong=0.05)])
    assert not result.excluded
    assert dict(result.ranking)["b"] > 0


def test_one_wrong_clue_does_not_beat_two_right_ones():
    clues = [clue(n, {"đúng": 1, "sai": 0.05}) for n in "xy"] + [clue("nhầm", {"đúng": 0, "sai": 1})]
    assert infer({"đúng": 1, "sai": 1}, clues).ranking[0][0] == "đúng"


def test_certain_clues_that_exclude_everything_are_reported():
    with pytest.raises(Contradiction, match="y"):
        infer({"a": 1, "b": 1}, [clue("x", {"a": 1, "b": 0}, 0), clue("y", {"a": 0, "b": 1}, 0)])


def test_clue_that_fits_nothing_changes_nothing_but_is_visible():
    result = infer({"a": 3, "b": 1}, [clue("x", {"a": 0, "b": 0})])
    assert dict(result.ranking) == pytest.approx({"a": 0.75, "b": 0.25})
    assert result.fit["a"]["x"] == 0


def test_order_of_clues_does_not_matter():
    clues = [clue("x", {"a": 0.9, "b": 0.3, "c": 0.5}), clue("y", {"a": 0.2, "b": 0.7, "c": 0.5}, 0.2), clue("z", {"a": 1, "b": 1, "c": 0}, 0)]
    prior = {"a": 1, "b": 2, "c": 5}
    assert dict(infer(prior, clues).ranking) == pytest.approx(dict(infer(prior, clues[::-1]).ranking))


def test_credible_set_is_smallest_group_reaching_mass():
    result = infer({"a": 70, "b": 20, "c": 10}, [])
    assert result.credible(0.7) == ["a"]
    assert result.credible(0.8) == ["a", "b"]


def test_best_question_splits_evenly_and_useless_one_gains_nothing():
    result = infer({"a": 1, "b": 1, "c": 1, "d": 1}, [])
    ranked = next_questions(
        result, {"vô ích": lambda o: "như nhau", "chia đôi": lambda o: str(o in "ab"), "chia lệch": lambda o: str(o == "a")}
    )
    assert [q for q, _ in ranked] == ["chia đôi", "chia lệch", "vô ích"]
    assert ranked[0][1] == pytest.approx(1)
    assert ranked[-1][1] == 0


@pytest.mark.parametrize("prior, fits", [({}, {}), ({"a": 0}, {"a": 1}), ({"a": 1}, {"a": 1.5})])
def test_rejects_bad_input(prior, fits):
    with pytest.raises(ValueError):
        infer(prior, [clue("x", fits)])
