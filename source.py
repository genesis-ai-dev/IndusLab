"""Validate local copies of the pinned catalogue, image mapping and file inventory."""

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
RAW = DATA / "raw"
REV = "fc8813a52e183d19c441631dc26c33a4dccbea39"
SOURCES = {
    "inscriptions.csv": "b8dcb325a2e2cd3cde12ac12e7a418b0348e45713c9ee28aad81b645d2ac5ee4",
    "mapping.json": "5b10d97b54ce747d4747c695f5a37966e74c958bb577860a25bf516b88549b3a",
    "tree.json": "837f215efb6dc7cb1e3dd70e1f337f10f176499d3ea15c1f0ef2f204c00f1c2d",
}


def photos(data):
    tree = json.loads(data)
    if tree["sha"] != REV or tree["truncated"]:
        raise ValueError("Unexpected source revision or incomplete file list")
    prefix = "public/seal_images/"
    return sorted(
        x["path"][len(prefix) :] for x in tree["tree"] if x["path"].startswith(prefix)
    )


def verify(name, data):
    # The API may vary JSON formatting. Pin the exact list of filenames used.
    payload = "\n".join(photos(data)).encode() if name == "tree.json" else data
    if hashlib.sha256(payload).hexdigest() != SOURCES[name]:
        raise ValueError(
            f"Unexpected bytes in {name}. Check the source before rebuilding."
        )


def prepare(lipi=None):
    if lipi is not None:
        base = lipi / "src/assets/data"
        records = base / "inscriptions.csv"
        mapping = base / "seal_id_and_image_mapping.json"
        verify("inscriptions.csv", records.read_bytes())
        verify("mapping.json", mapping.read_bytes())
        filenames = sorted(
            x.name
            for x in (lipi / "public/seal_images").iterdir()
            if x.is_file() and x.name != ".DS_Store"
        )
        if (
            hashlib.sha256("\n".join(filenames).encode()).hexdigest()
            != SOURCES["tree.json"]
        ):
            raise ValueError(
                "Unexpected list of image names. Check the source revision or use the metadata-only input."
            )
        return records, mapping, filenames
    for name in SOURCES:
        path = RAW / name
        if not path.is_file():
            raise SystemExit(
                f"Missing {name}. See README.md for local inputs, or open index.html for the demo."
            )
        verify(name, path.read_bytes())
    return (
        RAW / "inscriptions.csv",
        RAW / "mapping.json",
        photos((RAW / "tree.json").read_bytes()),
    )
