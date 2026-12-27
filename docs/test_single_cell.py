import pytest

import single_cell as s

A, HOST, ERR = "MC38-A", "host_only_or_low_tumor", "stream_error"


@pytest.mark.parametrize("runs,want", [
    ([("r1", A, "7/37", "MC38-A(low_depth)")], ("A", "single cells", "7/37", "r1")),
    ([("r1", A, "30/50", "insufficient_coverage"), ("r2", A, "20/41", "MC38-A(low_depth)")], ("A", "single cells", "20/41", "r2")),
    ([("r1", HOST, "0/0", ""), ("r2", A, "9/30", "MC38-A")], ("A", "single cells", "9/30", "r2")),
    ([("r1", ERR, ERR, "")], None)])
def test_runs_of_a_study_are_joined(runs, want):
    assert s.join(runs) == want


def test_a_weak_call_says_so():
    assert "names nothing" in s.join([("r", "MC38-B", "8/57", "insufficient_coverage")])[1]
    assert "not compared" in s.join([("r", A, "6/11", "")])[1]
    assert "or MCA205" in s.join([("r", "MC38-B", "20/105", "B/MCA205-shared")])[1]
    assert s.join([("r", HOST, "0/3", "")])[::3] == ("none", "r")


def test_the_confirmed_run_is_shown_and_the_other_is_named():
    got = s.join([("r1", "MC38-B", "99/153", "B/MCA205-shared"), ("r2", "MC38-B", "61/96", "MC38-B(low_depth)")])
    assert got[2:] == ("61/96", "r2") and "for the run r1" in got[1]
    assert s.join([("r1", A, "20/41", ""), ("r2", A, "6/26", "MC38-A(low_depth)")])[2:] == ("6/26", "r2")


def test_unknown_words_and_two_tumors_stop_the_build():
    with pytest.raises(KeyError):
        s.join([("r", "MC38-Z", "9/9", "")])
    with pytest.raises(ValueError):
        s.join([("r", A, "9/9", ""), ("q", "MC38-B", "9/9", "")])
