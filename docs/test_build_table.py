import pytest

import build_table as b


@pytest.mark.parametrize("found,expected", [
    ({"x": ("A", ""), "y": ("A", "low fraction")}, ("A", "agree")),
    ({"x": ("A", ""), "y": ("none", "")}, ("A", "one source")),
    ({"x": ("none", ""), "y": ("none", "")}, ("none", "no call")),
    ({"x": ("A", ""), "y": ("B", "")}, ("", "conflict")),
    ({"x": ("A", ""), "y": ("other", "CT26")}, ("", "conflict")),
    ({"x": ("A", ""), "y": ("B", ""), "z": ("mixed", "")}, ("", "conflict")),
    ({"x": ("mixed", "m"), "y": ("C", "")}, ("mixed", "partly agree")),
    ({"x": ("mixed", "m"), "y": ("mixed", "n")}, ("mixed", "partly agree")),
    ({"x": ("other", "B16F10"), "y": ("other", "B16-F10")}, ("other", "agree")),
    ({"x": ("other", "CT26"), "y": ("other", "B16-F10")}, ("", "conflict")),
    ({"x": ("other", "4T1"), "y": ("other", "not named")}, ("other", "partly agree"))])
def test_agreement(found, expected):
    assert b.agreement(found)[:2] == expected


@pytest.mark.parametrize("title", ["</script><b>x", "<!--<script>"])
def test_a_title_cannot_break_the_page(title):
    page = b.render([dict.fromkeys(b.COLUMNS, "") | {"title": title}])["index.html"]
    assert title not in page and "\\u003c" in page


def test_titles_lose_their_markup():
    assert b.plain("&lt;i&gt;Kras&lt;/i&gt; and CD8<sup>+</sup>, p < 0.05") == "Kras and CD8+, p < 0.05"


def test_a_control_sample_is_not_counted_as_evidence():
    row = {"study": "PRJNA1129022", "final_assignment": "CT26 (BALB/c colon tumor)", "registered_call": "x"}
    assert b.wilder(row)[0] == "none" and b.wilder(row | {"study": "other"})[0] == "other"


def test_our_single_cell_calls_keep_their_label():
    row = dict(run="r", call="A", label="ours alone", note="n", A="5/9", B="0/3", C="0/4", D="0/5")
    assert b.own_cells(row) == ("A", "one single-cell sample; ours alone: n", "5/9", "r")
    assert b.own_cells(row | {"call": "none", "label": ""}) == ("none", "one single-cell sample; n", "", "r")


def test_our_dna_calls_say_what_was_read():
    row = dict(run="r", data="exome", call="B", label="few marks", note="n", A="0/9", B="6/14", C="0/4", D="0/5")
    assert b.own_dna(row) == ("B", "one exome; few marks: n", "6/14", "r") and b.own_dna(row | {"call": "none", "label": ""}) == ("none", "one exome; n", "", "r")


def test_the_same_reads_point_at_each_other_and_say_the_same():
    table = {r["study"]: r for r in b.local("table.tsv")}
    pairs = {s: r["same_data_as"] for s, r in table.items() if r["same_data_as"]}
    assert len(pairs) == 6 and all(pairs[o] == s and table[o]["tumor"] == table[s]["tumor"] for s, o in pairs.items())


def test_no_call_says_why():
    row = {"study": "x", "final_assignment": "not assigned (too few covered sites)", "registered_call": "no call"}
    assert "little tumor" in b.wilder(row)[1] and "too few" in b.wilder(row | {"registered_call": "not readable"})[1]


def test_our_spatial_calls_say_what_was_read():
    row = dict(run="r", call="A", label="firm", note="n", A="5/9", B="0/3", C="0/4", D="0/5")
    assert b.own_spatial(row) == ("A", "Visium slides; firm: n", "5/9", "r")
    table = {r["study"]: r for r in b.local("table.tsv") if r["lineorigin_spatial"]}
    assert {s: (r["tumor"], r["agreement"], r["named_by"]) for s, r in table.items()} == dict.fromkeys(["PRJNA1142005", "PRJNA872761"], ("A", "one source", "lineorigin_spatial"))
