"""Offline audit, no dependency or database mutation. Run with python3 -B audit.py."""

import csv
import re
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parents[1] / "results"
HERE.mkdir(exist_ok=True)
ROOT = HERE.parent / "data"


def read(name):
    with (ROOT / name).open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def save(name, rows):
    with (HERE / name).open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


objs = {
    r["object_id"]: r
    for r in read("csv/objects.csv")
    if r["site"] == "Harappa" and r["cisi"] != "H-356"
}
lines = defaultdict(list)
for row in read("csv/inscriptions.csv"):
    if row["object_id"] in objs:
        lines[row["object_id"]].append(row)
print("Harappa objects after H-356", len(lines))
rows = []
A = "400-740-176"
X = "690-368-817"
Y = "690-365-817"
for oid, records in lines.items():
    obj = objs[oid]
    shape = records[0]["shape"]
    motifs = sorted({r["symbol"] for r in records if r["symbol"] != "None"})
    texts = sorted([r["transcription"] for r in records])
    full = [
        s.strip("+")
        for s in texts
        if re.fullmatch(r"\+\d{3}(?:-\d{3})*\+", s) and "000" not in s
    ]
    clean = len(full) == len(texts)
    hasX = any(X in s or Y in s for s in texts)
    amount = [
        n for s in full for n in re.findall(r"(?:700-03([234])|03([234])-700)", s)
    ]
    amount = ";".join("".join(t) for t in amount)
    partners = [s for s in full if "740" in s and X not in s and Y not in s]
    partner032 = any("032" in s for s in partners)
    close690 = any(s.startswith("690-") for s in full)
    close740 = any(
        s.startswith("740-") or s.startswith("400-740-") or s.startswith("090-740-")
        for s in partners
    )
    endings = [
        "760 740"
        if s.startswith("740-760-")
        else "740 400"
        if s.startswith("400-740-")
        else "740 090"
        if s.startswith("090-740-")
        else "740"
        if s.startswith("740-")
        else "other"
        for s in partners
    ]
    tab = obj["object_type"].startswith("TAB:")
    if not tab and not (A in full and "700-033" in full):
        continue
    rows.append(
        dict(
            tablet=tab,
            id=obj["cisi"] or "#" + oid,
            shape=shape,
            motifs=" ".join(motifs),
            fish_body=shape == "fish",
            fish_picture="Fish" in motifs,
            design=" | ".join(texts),
            clean=clean,
            intact=all(r["preservation"] == "complete" for r in records),
            X=hasX,
            strictX=X in full,
            mid365=Y in full,
            amount=amount,
            exact_A3=A in full and "700-033" in full,
            partner032=partner032,
            ending=";".join(endings),
            alternate=clean and len(full) == 2 and close690 and close740 and not amount,
        )
    )
save("audit.csv", rows)
save(
    "examples.csv",
    [r for r in rows if r["X"] or r["alternate"] or r["exact_A3"] or r["fish_body"]],
)
print(
    "X family", Counter((r["shape"], r["amount"], r["ending"]) for r in rows if r["X"])
)
print("A3 total", sum(r["exact_A3"] for r in rows))
print(
    "prisms A3",
    Counter(
        (r["motifs"], r["design"])
        for r in rows
        if r["exact_A3"] and r["shape"] == "prism"
    ),
)
rows = [r for r in rows if r["tablet"]]
print("Tablet count", len(rows))
for r in rows:
    if r["alternate"] or r["X"]:
        print(r["id"], r["design"], r["shape"], r["ending"], r["partner032"])
for clear in [False, True]:
    sub = [r for r in rows if r["alternate"] and (r["intact"] or not clear)]
    print(
        "intact only?",
        clear,
        "distinct text bundles, 690 on one side & 740 ending other",
        Counter(
            (r["strictX"], r["fish_body"])
            for r in {q["design"]: q for q in sub}.values()
        ),
    )
print(
    "X and fish motif, nonfish body",
    [r["id"] for r in rows if r["X"] and r["fish_picture"] and not r["fish_body"]],
)
for query in ["fish_picture", "fish_body"]:
    print(
        query,
        "all",
        sum(r[query] for r in rows),
        "with X",
        sum(r[query] and r["X"] for r in rows),
        "with X and quantity",
        sum(r[query] and r["X"] and bool(r["amount"]) for r in rows),
    )
print(
    "clean fish body by X and amount",
    Counter((r["X"], r["amount"]) for r in rows if r["clean"] and r["fish_body"]),
)
# Narrower matched comparison. Freeze shape and inspect inconsistencies within bundles.
for name, predicate in [
    ("plain 740 and 032", lambda r: r["ending"] == "740" and r["partner032"]),
    (
        "two records, plain 740 and 032",
        lambda r: r["ending"] == "740"
        and r["partner032"]
        and r["design"].count(" | ") == 1,
    ),
    ("fish body", lambda r: r["fish_body"]),
]:
    groups = defaultdict(set)
    for r in rows:
        if r["clean"] and r["intact"] and predicate(r):
            groups[r["design"]].add((r["fish_body"], r["X"], bool(r["amount"])))
    assert all(len(values) == 1 for values in groups.values())
    print(name, "body,X,U", Counter(next(iter(v)) for v in groups.values()))
