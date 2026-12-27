"""Harappa tablets: do fish-like codes identify fish when counts vary?"""

import csv
import re
import sqlite3
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

p = Path(__file__).resolve().parents[1] / "results"
p.mkdir(exist_ok=True)
db = sqlite3.connect((p.parent / "data/indus.sqlite").as_uri() + "?mode=ro", uri=True)
raw = defaultdict(list)
for obj, ref, kind, shape, symbol, direction, complete, t in db.execute(
    """select object_id,coalesce(nullif(cisi,''),'#'||object_id),object_type,shape,symbol,direction,complete,transcription from objects join inscriptions using(object_id) where site='Harappa' and object_type in ('TAB:I','TAB:B') order by object_id,id"""
):
    raw[obj].append((ref, kind, shape, symbol, direction, complete, t))


def bound(t):
    return bool(re.fullmatch(r"\+\d{3}(-\d{3})*\+", t)) and "000" not in t


def amount(t):
    return bool(re.fullmatch("700 03[234]|03[234] 700", t))


def write(name, rows):
    with (p / name).open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


rows = []
for obj, records in raw.items():
    if not all(bound(r[-1]) and r[-2] == "Y" for r in records):
        continue
    seq = [" ".join(reversed(r[-1][1:-1].split("-"))) for r in records]
    amounts = {int(t.replace("700", "")) for t in seq if amount(t)}
    other = sorted(set(t for t in seq if not amount(t)))
    if len(amounts) != 1 or len(other) != 1:
        continue
    text = other[0]
    ref, kind, shape, symbol, *_ = records[0]
    if len(set((x[2], x[3]) for x in records)) > 1:
        continue
    rows.append(
        dict(
            ref=ref,
            kind=kind,
            shape=shape,
            picture=symbol,
            n=amounts.pop() - 30,
            label=text,
            direction="/".join(
                x[4]
                for x in records
                if not amount(" ".join(reversed(x[-1][1:-1].split("-"))))
            ),
            body=int(shape == "fish"),
            icon=int(symbol == "Fish"),
            W=int(bool(re.fullmatch(r"692 (001|060) 240 (603|636|642) 740", text))),
            grid=int(bool(re.search("240 (603|63[0245679]|64[023]) ", text))),
            fishcode=int(bool(set(text.split()) & {"220", "240"})),
        )
    )
write("sample.csv", rows)


def collapse(rows):
    return list(
        {
            (r["kind"], r["shape"], r["picture"], r["n"], r["label"]): r for r in rows
        }.values()
    )


print("Objects / designs", len(rows), len(collapse(rows)))
for scope, rs in [
    ("all", rows),
    ("design", collapse(rows)),
    ("noW", collapse([r for r in rows if not r["W"]])),
    ("prisms", collapse([r for r in rows if r["shape"] == "prism"])),
    ("shape_only", collapse([r for r in rows if r["shape"] != "prism"])),
]:
    for key in ["fishcode", "grid", "642", "240", "220"]:
        print(
            scope,
            key,
            Counter(
                (
                    r[key] if key in r else int(key in r["label"].split()),
                    r["body"],
                    r["icon"],
                )
                for r in rs
            ),
        )
labels = defaultdict(list)
for r in rows:
    labels[r["label"]].append(r)
out = []
for label, rs in sorted(labels.items()):
    if len(set(r["n"] for r in rs)) < 2:
        continue
    out.append(
        dict(
            label=label,
            counts=" ".join(map(str, sorted(set(r["n"] for r in rs)))),
            fish_bodies=sum(r["body"] for r in rs),
            fish_icons=sum(r["icon"] for r in rs),
            cases=" | ".join(
                f"{r['ref']} {r['n']} {r['shape']} {r['picture']}" for r in rs
            ),
        )
    )
write("variable.csv", out)
print("Variable labels", len(out))
for r in rows:
    if r["body"] or r["icon"]:
        print(r["ref"], r["shape"], r["label"], r["n"], r["picture"])

pairs = []
for a, b in combinations(collapse(rows), 2):
    if not (a["shape"] == b["shape"] == "prism" and a["n"] == b["n"]):
        continue
    x, y = a["label"].split(), b["label"].split()
    if len(x) != len(y) or len(x) < 2:
        continue
    diff = [j for j in range(len(x)) if x[j] != y[j]]
    if len(diff) != 1:
        continue
    pairs.append(
        dict(
            n=a["n"],
            left=a["ref"],
            label1=a["label"],
            motif1=a["picture"],
            right=b["ref"],
            label2=b["label"],
            motif2=b["picture"],
            difference=diff[0] + 1,
            same_kind=a["kind"] == b["kind"],
            same_dir=a["direction"] == b["direction"],
        )
    )
write("prism_pairs.csv", pairs)
print(pairs)
for group in ["TAB:I", "TAB:B"]:
    print(
        "First position 240",
        group,
        [
            (r["ref"], r["picture"])
            for r in rows
            if r["kind"] == group
            and r["shape"] == "prism"
            and r["label"].startswith("240 ")
        ],
    )
print("A suffix")
for a in rows:
    if (
        a["shape"] == "prism"
        and a["label"].endswith("176 740 400")
        and a["label"] != "176 740 400"
    ):
        print(a)
print("All Harappa prisms matching new prefixes, including no count field")
for obj, records in raw.items():
    for ref, kind, shape, symbol, direction, complete, t in records:
        if shape == "prism" and (t.endswith("240+") or t.endswith("791+")):
            print(ref, kind, symbol, t)
cross = []
for ref, site, kind, shape, symbol, cult, trans in db.execute(
    """SELECT cisi,site,object_type,shape,symbol,cult,transcription FROM objects JOIN inscriptions USING(object_id) WHERE transcription LIKE '%740-100-240%' OR transcription LIKE '%740-176-240%' OR transcription LIKE '%740-176-791%' OR transcription LIKE '%740-100-791%' ORDER BY cisi"""
):
    cross.append(
        dict(
            reference=ref,
            site=site,
            kind=kind,
            shape=shape,
            symbol=symbol,
            cult=cult,
            raw_catalogue_order=trans,
        )
    )
write("cross.csv", cross)
