"""Cross-medium test. Run with Python 3 and scipy. No input files modified."""

import csv
import re
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

from scipy.stats import hypergeom

D = Path(__file__).resolve().parents[1] / "results"
D.mkdir(exist_ok=True)


def write(name, rows):
    with (D / name).open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def line(t):
    if re.fullmatch(r"\+\d{3}(-\d{3})*\+", t) and "000" not in t:
        return tuple(t.strip("+").split("-")[::-1])
    return ()


def join(t):
    return " ".join(t)


def words(t):
    return {t[i : i + j] for j in range(1, 4) for i in range(len(t) - j + 1)}


records = []
amounts = defaultdict(lambda: defaultdict(list))
gram = defaultdict(lambda: defaultdict(set))
M = defaultdict(lambda: defaultdict(list))
for r in csv.DictReader((D.parent / "data/designs.csv").open()):
    if r["clean"] != "True":
        continue
    oid = r["cisi"] or "#" + r["object_id"]
    ts = [line(x) for x in r["bundle"].split(" | ")]
    if not all(ts):
        continue
    records.append((oid, ts, r))
    if r["site"] == "Harappa" and r["object_type"].startswith("TAB:"):
        for t in ts:
            if len(t) == 2 and t[1] == "700" and t[0] in ("032", "033", "034"):
                for label in set(ts) - {t}:
                    if oid not in amounts[label][t[0]]:
                        amounts[label][t[0]].append(oid)
    if (
        r["object_type"] == "SEAL:S"
        and len(ts) == 1
        and r["broad"] not in ("", "?", "Unknown")
    ):
        M[r["site"], ts[0]][r["broad"]].append(oid)
labels = {t: counts for t, counts in amounts.items() if len(counts) >= 2}
roots = {w for t in labels for w in words(t)}
for oid, ts, r in records:
    for t in ts:
        for i, k in enumerate(t):
            if k != "740":
                continue
            end = i - int(i > 0 and t[i - 1] == "760")
            mode = (
                "modified"
                if end < i
                else "extended"
                if t[i + 1 : i + 2] == ("090",)
                else "plain"
            )
            for j in range(1, min(end, 3) + 1):
                w = t[end - j : end]
                if w in roots:
                    gram[w][mode].add(oid)
S = [
    (site, words(t), next(iter(m)), ",".join(next(iter(m.values()))))
    for (site, t), m in M.items()
    if len(m) == 1
]
sites = Counter(s for s, _, _, _ in S)
motifs = sorted({m for _, _, m, _ in S})


def test(w, m, exclude=None):
    h = 0
    dist = [1.0]
    support = []
    hits = []
    total = 0
    nm = 0
    nt = 0
    for site in sites:
        if site == exclude:
            continue
        sub = [(ws, y, oid) for s, ws, y, oid in S if s == site]
        a = sum(w in ws for ws, y, o in sub)
        b = sum(m == y for ws, y, o in sub)
        found = [o for ws, y, o in sub if w in ws and y == m]
        if found:
            support.append(site)
            hits += found
        h += len(found)
        total += a
        nm += b
        nt += len(sub)
        if a * b:
            e = [0.0] * (len(dist) + min(a, b))
            for i, p in enumerate(
                hypergeom.pmf(list(range(min(a, b) + 1)), len(sub), a, b)
            ):
                for j, x in enumerate(dist):
                    e[i + j] += p * x
            dist = e
    return dict(
        hit=h,
        with_root=total,
        all_motif=nm,
        n=nt,
        sites=len(support),
        places=";".join(support),
        ids=" ".join(hits),
        p=min(1.0, sum(dist[h:])),
    )


rows = []
inventory = []
for w in sorted(roots):
    g = gram[w]
    ctx = [left for left in labels if w in words(left)]
    inventory.append(
        dict(
            root=join(w),
            labels="; ".join(map(join, ctx)),
            tablets=" ".join(
                sorted(
                    {i for left in ctx for ids in labels[left].values() for i in ids}
                )
            ),
            **{k: len(g[k]) for k in ("plain", "modified", "extended")},
        )
    )
    if not g["plain"] or not (g["modified"] or g["extended"]):
        continue
    for m in motifs:
        out = test(w, m)
        rows.append(
            dict(
                root=join(w),
                image=m,
                **out,
                without_largest_site_p=test(w, m, sites.most_common(1)[0][0])["p"],
            )
        )
rows.sort(key=lambda r: r["p"])
for row in rows:
    row["adjusted_p"] = min(1.0, row["p"] * len(rows))
write("roots.csv", inventory)
write("seal_results.csv", rows)
write(
    "label_amounts.csv",
    [
        dict(
            label=join(t), **{k: " ".join(c.get(k, [])) for k in ("032", "033", "034")}
        )
        for t, c in labels.items()
    ],
)
print(
    len(labels),
    len(roots),
    len(S),
    len(M) - len(S),
    sites.most_common(2),
    len(rows),
    len(motifs),
)

# Follow up the near-reversal H-2108 / H-2109. Keep the catalogue's 014 and 025 distinct.

pairs = []
for oid, ts, r in records:
    if r["site"] != "Harappa" or not r["object_type"].startswith("TAB:"):
        continue
    for a in ts:
        if a[-1:] != ("690",) or len(a) < 2:
            continue
        for b in ts:
            tail = next(
                (
                    e
                    for e in (("740", "400"), ("740", "090"), ("740",))
                    if b[-len(e) :] == e
                ),
                None,
            )
            if not tail or len(b) <= len(tail):
                continue
            pairs.append(
                dict(
                    id=oid,
                    a=join(a[:-1]),
                    b=join(b[: -len(tail)]),
                    end=join(tail),
                    shape=r["shape"],
                    motif=r["symbol"],
                    area=r["area_section"],
                    period=r["time"],
                )
            )
write("two_endings.csv", pairs)
rev = []
for x, y in combinations(pairs, 2):
    if x["end"] != y["end"]:
        continue
    left = (x["a"].split(), x["b"].split())
    r = (y["b"].split(), y["a"].split())
    if [len(t) for t in left] != [len(t) for t in r]:
        continue
    err = [sum(u != v for u, v in zip(a, b)) for a, b in zip(left, r)]
    if min(err) == 0 and sum(err) <= 1:
        rev.append([x["id"], y["id"], err])
print("690 and 740 variants", len(pairs), "exact and one-change reversals", rev)
selected = []
for oid, ts, r in records:
    if any(
        t[:2]
        in [
            ("025", "032"),
            ("027", "032"),
            ("028", "032"),
            ("014", "032"),
            ("059", "032"),
        ]
        for t in ts
    ) or any(
        "240 100 740" in join(t)
        or "240 176 740" in join(t)
        or "791 176 740" in join(t)
        or "791 100 740" in join(t)
        for t in ts
    ):
        selected.append(
            dict(
                id=oid,
                site=r["site"],
                text=" / ".join(map(join, ts)),
                body=r["shape"],
                motif=r["symbol"],
                area=r["area_section"],
                period=r["time"],
                photo=r["photo"],
            )
        )
write("contrasts.csv", selected)
