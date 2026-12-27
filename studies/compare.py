"""Compare motifs on counted incised prisms with an explicit denominator."""

import argparse
import csv
from pathlib import Path

DEMO = [
    ("Demo A", "025 032 740", "4", "Fish"),
    ("Demo B", "025 032 740", "4", "Fish"),
    ("Demo C", "027 032 740 400", "3", "Bull"),
    ("Demo D", "137 400", "3", "Fish"),
    ("Demo E", "240 176 740 400", "2", "Bird"),
    ("Demo F", "176 740 400", "3", "None"),
]


def compare(rows, collapse=False, depicted=False):
    groups = {"target": [0, 0], "other": [0, 0]}
    seen = set()
    for ref, label, count, picture in rows:
        if depicted and picture in {"None", "-", "", "?"}:
            continue
        key = (label, count, picture)
        if collapse and key in seen:
            continue
        seen.add(key)
        family = label.split()[:3] in (["025", "032", "740"], ["027", "032", "740"])
        group = groups["target" if family else "other"]
        group[0] += int(picture == "Fish")
        group[1] += 1
    return groups


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sample", type=Path, help="Local sample.csv from counted.py")
    args = parser.parse_args()
    if args.sample:
        with args.sample.open(encoding="utf8") as f:
            rows = [
                (r["ref"], r["label"], r["n"], r["picture"])
                for r in csv.DictReader(f)
                if r["shape"] == "prism" and r["kind"] == "TAB:I"
            ]
        print("Local sample", len(rows), "incised prisms")
    else:
        rows = DEMO
        print("Synthetic demonstration. All six records are invented.")
    print(
        "Fish motifs / total for labels starting 025 or 027 followed by 032 740, versus other labels"
    )
    for collapse in (False, True):
        for depicted in (False, True):
            groups = compare(rows, collapse, depicted)
            print(
                "Designs" if collapse else "Objects",
                "with motif" if depicted else "all",
                *(f"{k} {v[0]}/{v[1]}" for k, v in groups.items()),
            )
