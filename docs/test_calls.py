import pytest

import calls


@pytest.mark.parametrize("verdict,call", [
    ("MC38-A", "A"), ("MC38-A(low_fraction)", "A"), ("several:MC38-A,MC38-A(low_fraction)", "A"), ("several:CT26,MC38-B", "mixed"),
    ("mixture:MC38-B+CT26", "mixed"), ("none_detected", "none"), ("4T1", "other"), ("unconfirmed-E", "other")])
def test_mc38id(verdict, call):
    assert calls.mc38id_call(verdict)[0] == call


def test_preprint():
    assert calls.preprint_call("KRAS G13R tumor")[0] == "C"
    assert calls.preprint_call("non-tumor sample: muscle")[0] == "none"


def test_unknown_words_stop_the_build():
    for f in (calls.mc38id_call, calls.preprint_call):
        with pytest.raises(ValueError):
            f("something new")


def test_changed_source_file_is_refused(tmp_path, monkeypatch):
    monkeypatch.setattr(calls, "CACHE", tmp_path)
    (tmp_path / f"{calls.FILES['mc38id'][1][:16]}.tsv").write_text("study\tverdict\n")
    with pytest.raises(SystemExit):
        calls.fetch("mc38id")
