"""Build ct26/index.html from ct26/table.tsv, ct26/held_back.txt (how many studies are not shown) and ct26/page.html. `--check` compares instead of writing."""
import csv, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent / "ct26"


def render():
    with open(HERE / "table.tsv", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    with open(HERE.parent / "table.tsv", encoding="utf-8", newline="") as f:
        mc38 = {r["study"] for r in csv.DictReader(f, delimiter="\t")}
    held = int((HERE / "held_back.txt").read_text())
    data = [r | {"mc38": r["study"] in mc38} for r in rows]                 # the study is in the MC38 lookup too
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")      # cannot end the script element
    page = (HERE / "page.html").read_text(encoding="utf-8")
    one = sum(r["answer"] == "CT26" for r in rows)
    for old, new in (("/*DATA*/[]", text), ("{{ALL}}", str(len(rows) + held)), ("{{CT26}}", str(one)), ("{{HELD}}", "" if not held else f"{held} more {'studies were' if held > 1 else 'study was'} read and {'are' if held > 1 else 'is'} not listed, because what we read does not settle the answer. ")):
        if old not in page:
            raise SystemExit(f"page.html lacks {old}")
        page = page.replace(old, new)
    return page


if __name__ == "__main__":
    page, target = render(), HERE / "index.html"
    if "--check" in sys.argv:
        raise SystemExit(0 if target.is_file() and target.read_text(encoding="utf-8") == page else "ct26/index.html differs from a fresh build")
    target.write_text(page, encoding="utf-8")
    print("ct26/index.html written")
