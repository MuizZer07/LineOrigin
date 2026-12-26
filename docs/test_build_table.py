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


def test_no_call_says_why():
    row = {"study": "x", "final_assignment": "not assigned (too few covered sites)", "registered_call": "no call"}
    assert "little tumor" in b.wilder(row)[1] and "too few" in b.wilder(row | {"registered_call": "not readable"})[1]
