"""Build b16/index.html from b16/table.tsv, b16/facts.json (the numbers in the text) and b16/page.html. `--check` compares instead of writing.
`--draft TABLE FACTS TARGET` builds a page with a banner that says that its answers are made up, for looking at it before there are any."""
import csv, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent / "b16"
BANNER = '<p style="border:3px solid #b3261e;border-radius:8px;padding:12px 14px;font-weight:700">DRAFT. Every answer and number on this page is made up. Not for anyone outside.</p>'


def render(table=None, facts=None, draft=False):
    with open(table or HERE / "table.tsv", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    with open(HERE.parent / "table.tsv", encoding="utf-8", newline="") as f:
        mc38 = {r["study"] for r in csv.DictReader(f, delimiter="\t")}
    n = json.loads(Path(facts or HERE / "facts.json").read_text()); held = n["held"]
    data = [r | {"mc38": r["study"] in mc38} for r in rows]                 # the study is in the MC38 lookup too
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")      # cannot end the script element
    page = (HERE / "page.html").read_text(encoding="utf-8")
    why = [f"{k} {say}" for k, say in ((held - n["single"], "because two samples did not settle the answer"), (n["single"], "because its record speaks of single cells")) if k]
    one = sum(r["answer"] == "B16" for r in rows)
    for old, new in (("{{ALL}}", str(len(rows) + held)), ("{{LISTED}}", str(len(rows))), ("{{B16}}", str(one)), ("{{JUDGED}}", str(n["judged"])), ("{{RIGHT}}", str(n["right"])), ("{{UNTOLD}}", str(n["untold"])), ("{{DRAFT}}", "\n" + BANNER if draft else ""),
                     ("{{HELD}}", "" if not held else f"The other {held} are not listed: {' and '.join(why)}. "), ("/*DATA*/[]", text)):       # the data last, so that no title is taken for a mark of the page
        if old not in page:
            raise SystemExit(f"page.html lacks {old}")
        page = page.replace(old, new)
    return page


if __name__ == "__main__":
    if "--draft" in sys.argv:
        table, facts, target = sys.argv[-3:]
        Path(target).write_text(render(table, facts, True), encoding="utf-8")
        raise SystemExit
    page, target = render(), HERE / "index.html"
    if "--check" in sys.argv:
        raise SystemExit(0 if target.is_file() and target.read_text(encoding="utf-8") == page else "b16/index.html differs from a fresh build")
    target.write_text(page, encoding="utf-8")
    print("b16/index.html written")
