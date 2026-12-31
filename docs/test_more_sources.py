import pytest

import build_table as b
import calls
import more_sources as m


def test_the_last_round_is_read_by_its_headings():
    text = "== segunda: 1\n   PRJNA1_SRR1    NA 1/2\n== nenhuma: 1\n   LLC1 >= 0,15: PRJNA2_SRR2   LLC1 9/9\n== terceira: 1\n   PRJNA3_SRR3    NC 1/2\n"
    assert m.last_round(text) == {"PRJNA1": ("B", "", "SRR1"), "PRJNA3": ("C", "", "SRR3")}
    assert m.last_round("== segunda: 1\n   PRJNA1_SRR1\n") == {"PRJNA1": ("B", "", "SRR1")}
    for bad in ("== quinta: 1\n", "== segunda: 1\n== quinta-extra: 1\n", "== segunda: 1\n   PRJNA1-SRR1    NA\n", "== segunda: 2\n   PRJNA1_SRR1    NA\n   PRJNA1_SRR2    NA\n"):
        with pytest.raises(ValueError):
            m.last_round(bad)


def test_calls_of_barra():
    found = m.barra()
    count = lambda c: sum(x[0] == c for x in found.values())
    assert len(found) == 255 and [count(c) for c in ("A", "B", "C", "D", "other", "none")] == [105, 65, 11, 2, 1, 71]       # the author's own totals for the named groups
    assert found["PRJNA698537"][0] == "D" and found["PRJNA1226250"][:2] == m.R270C and "PRJDB44915" not in found
    # single studies, not only totals: two of B and C exchanged would keep the totals
    assert found["PRJNA740039"][0] == "B" and found["PRJNA859788"] == ("C", "", "SRR20283758")


def test_every_named_call_of_barra_against_a_plain_reading_of_its_files():
    plain = {r["rotulo"].split("_")[0]: ("A", r["rotulo"].split("_")[1]) for r in calls.fetch("barra first") if r["veredito"] == "familia_A"}
    letter = {"segunda": "B", "terceira": "C", "quarta": "D", "par_R270C": "other", "principal": "A"}
    plain |= {r["bioproject"]: (letter[r["linhagem"]], r["run"]) for r in calls.fetch("barra lineages")}
    text = (calls.CACHE / f"{calls.FILES['barra last'][1][:16]}.tsv").read_text(encoding="utf-8")
    for block in text.split("\n== ")[1:]:
        if (name := block.split(":")[0]) in letter:
            plain |= {x.split("_")[0]: (letter[name], x.split("_")[1]) for x in block.split() if x.startswith("PRJ")}
    assert plain == {s: (c, run) for s, (c, _, run) in m.barra().items() if c != "none"} and len(plain) == 184


def test_calls_of_french():
    found, same = m.french()
    count = lambda c: sum(x[0] == c for x in found.values())
    assert len(found) == 29 and [count(c) for c in ("A", "B", "C", "D", "other", "none")] == [18, 3, 2, 2, 3, 1]            # 17 DNA studies of A and one RNA study; the whole of B is 16 in the text, 3 by number
    assert same == {"PRJEB64163": "PRJEB45588", "PRJEB45588": "PRJEB64163"}


def test_two_sources_can_agree_on_a_tumor_outside_the_four():
    assert b.agreement({"preprint": ("other", "a separate tumor with Trp53 R270C"), "barra": m.R270C}) == ("other", "agree", "wilder_2026,barra_2026")
