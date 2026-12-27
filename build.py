"""Build the database, CSV exports and the local explorer."""

import argparse
import csv
import hashlib
import json
import re
import sqlite3
from collections import defaultdict
from pathlib import Path

from source import DATA as root
from source import ROOT, prepare

if not __debug__:
    raise SystemExit("Build without -O to retain data checks")
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument(
    "--lipi",
    type=Path,
    help="Authorized local source directory. Defaults to metadata in data/raw.",
)
records_file, mapping_file, photos = prepare(parser.parse_args().lipi)
root.mkdir(exist_ok=True)
mapping = json.loads(mapping_file.read_bytes())
links = {f: k for k, v in mapping.items() for f in v}
assert set(links) <= set(photos)
db = sqlite3.connect(":memory:")
db.executescript("""
create table objects(object_id text primary key, cisi text unique, site text, material text, object_type text);
create table inscriptions(id text primary key, object_id text references objects, region text, area_section text,
 block_house text, room_grid text, excavation_id text, time text, period text, phase text, depth text,
 boss text,color text,shape text,cross_section text,preservation text,symbol text,cult text,sides text,
 condition text,complete text,direction text,source_class text,text_length text,reported_signs integer,
 h text,v text,th text,horizontal_mm text,vertical_mm text,thickness_mm text,transcription text);
create table tokens(id text references inscriptions, position integer, segment integer, code text, is_sign integer, primary key(id,position));
create table images(path text primary key, catalogue_key text, object_id text references objects, match_method text, impression_hint integer);
create index token_code on tokens(code);
create index inscription_object on inscriptions(object_id);
create index image_object on images(object_id);
create view object_signs as select distinct object_id,code from tokens join inscriptions using(id) where is_sign=1;
create view sign_material as
with totals as (select material,count(*) as objects_total from objects group by material)
select codes.code,totals.material,coalesce(hits.n,0) as objects_with_sign,objects_total,
round(100.0*coalesce(hits.n,0)/objects_total,3) as pct
from (select distinct code from object_signs) codes cross join totals
left join (select code,material,count(*) n from objects join object_signs using(object_id) group by code,material) hits
on hits.code=codes.code and hits.material=totals.material;
create view count_review as select id,transcription,reported_signs,sum(is_sign) parsed_signs from inscriptions join tokens using(id)
group by id having reported_signs<>sum(is_sign);
""")


def put(table, row):
    db.execute(
        "insert into " + table + " values(" + ",".join("?" * len(row)) + ")", row
    )


objects, by_key, cards = {}, {}, {}
with records_file.open(encoding="utf8", newline="") as stream:
    reader = csv.reader(stream)
    header = next(reader)
    assert header[34] == "text"
    for row in reader:
        r = [s.strip() for s in row[:35]]
        uid, key, region, site = r[:4]
        oid = uid.split(".")[0]
        key = None if key == "-" else key
        material = r[13].capitalize() if r[13] != "-" else "Unknown"
        obj = (oid, key, site, material, r[20])
        if oid not in objects:
            objects[oid] = obj
            put("objects", obj)
            if key:
                by_key[key] = oid
            cards[oid] = [*obj, [], []]
        assert objects[oid] == obj
        put(
            "inscriptions",
            [uid, oid, region, *r[4:13], *r[14:20], *r[21:24], r[24].upper(), *r[25:]],
        )
        cards[oid][5].append([uid, r[34], r[24].upper(), r[18], r[23], r[17]])
        pos = 0
        for seg, part in enumerate(r[34].split("/"), 1):
            for code in re.findall(r"\d+", part):
                assert len(code) == 3
                pos += 1
                put("tokens", (uid, pos, seg, code, int(code not in ("000", "999"))))
for f in sorted(photos, key=lambda f: ("_imp" in f.lower(), f)):
    key = links.get(f)
    method = "source_map" if key else "filename"
    if not key:
        candidate = f.split("_")[0]
        key = candidate if candidate in by_key else None
    oid = by_key.get(key)
    put(
        "images",
        (
            "images/" + f,
            key,
            oid,
            method if key else "unassigned",
            int("_imp" in f.lower()),
        ),
    )
# Preserve source associations and layer editorial decisions over them.
db.execute(
    "create table reviewed_images(path text primary key references images(path),object_id text references objects,method text)"
)
with (ROOT / "review/links.csv").open(encoding="utf8") as f:
    paths = {
        hashlib.sha256(("images/" + x).encode()).hexdigest(): "images/" + x
        for x in photos
    }
    edits = {paths[a["path_sha256"]]: a for a in csv.DictReader(f)}
assert len(edits) == 239 and set(edits) <= set("images/" + x for x in photos)
linked = defaultdict(list)
for oid, path, method in db.execute(
    "select object_id,path,match_method from images order by path"
):
    if path in edits:
        edit = edits[path]
        oid = edit["object_id"]
        method = edit["action"]
        if oid:
            assert objects[oid][1] == edit["catalogue_id"]
    if oid:
        put("reviewed_images", (path, oid, method))
        linked[oid].append((path, method))
db.row_factory = sqlite3.Row
groups = defaultdict(list)
for row in db.execute("select * from inscriptions order by cast(object_id as int), id"):
    groups[row["object_id"]].append(row)


def rank(pair):
    path, method = pair
    return (
        method == "recovered",
        0
        if path.endswith("_imp_a.jpg")
        else 1
        if "_imp_a" in path
        else 2
        if path.endswith("_A.jpg")
        else 3
        if "_A_" in path
        else 4,
        path,
    )


with (root / "designs.csv").open("w", newline="", encoding="utf8") as f:
    w = csv.writer(f)
    w.writerow(
        "object_id cisi site material object_type clean symbol broad bundle shape photo area_section time".split()
    )
    for oid, rows in groups.items():
        a = rows[0]
        symbol = a["symbol"]
        assert all(x["symbol"] == symbol and x["shape"] == a["shape"] for x in rows)
        clean = all(
            x["complete"] == "Y"
            and re.fullmatch(r"\+\d{3}(-\d{3})*\+", x["transcription"])
            and not set(re.findall(r"\d{3}", x["transcription"])) & {"000", "999"}
            for x in rows
        )
        broad = symbol.split(":")[0] if symbol not in ("", "None", "-") else ""
        views = sorted(linked[oid], key=rank)
        pic = views[0][0] if views else ""
        w.writerow(
            [
                *objects[oid],
                clean,
                symbol,
                broad,
                " | ".join(sorted(x["transcription"] for x in rows)),
                a["shape"],
                pic,
                a["area_section"],
                a["time"],
            ]
        )
        cards[oid][6] = [[p[7:], method] for p, method in views]
        cards[oid].extend([a["shape"], a["area_section"], a["time"]])
db.row_factory = None
assert not db.execute("pragma foreign_key_check").fetchall()
db.commit()
with sqlite3.connect(root / "indus.sqlite") as disk:
    db.backup(disk)
out = root / "csv"
out.mkdir(exist_ok=True)
for name in (
    "objects",
    "inscriptions",
    "tokens",
    "images",
    "reviewed_images",
    "object_signs",
    "sign_material",
    "count_review",
):
    cur = db.execute("select * from " + name)
    with (out / (name + ".csv")).open("w", newline="", encoding="utf8") as f:
        w = csv.writer(f)
        w.writerow([c[0] for c in cur.description])
        w.writerows(cur)
    print(name, db.execute("select count(*) from " + name).fetchone()[0])
(root / "catalog.json").write_text(
    json.dumps(list(cards.values()), separators=(",", ":")), encoding="utf8"
)
print("Open index.html and select data/catalog.json")
