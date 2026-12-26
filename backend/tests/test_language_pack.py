import csv

from tools import export_language_pack as pack
from tools import import_language_review as back


def test_comments_come_back(tmp_path):
    rows = pack.library_rows("mr")[:3]
    assert rows and all(len(r) == len(pack.HEAD) and r[0] and r[3] for r in rows)
    rows[0][4] = "please reword"
    path = tmp_path / "library_mr.csv"
    pack.write_csv(path, rows)
    found = back.comments_of(path)
    assert [x["comment"] for x in found] == ["please reword"]
    merged = back.merge(found, tmp_path / "comments.yaml")
    assert merged[0]["status"] == "open" and merged[0]["id"] == rows[0][0]
    with path.open(encoding="utf-8-sig", newline="") as f:
        assert next(csv.reader(f)) == pack.HEAD
