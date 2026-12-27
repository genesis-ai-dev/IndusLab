# IndusLab

An offline toolkit for comparing Indus inscriptions with the objects that carry them. Built at [Frontier R&D](https://github.com/genesis-ai-dev) as an experimental research project. Maintained by [@dadukhankevin](https://github.com/dadukhankevin).

**Can an illustration tell us what a sign means?** Two Harappa prisms carry the same apparent quantity and ending. One sign changes, and the picture changes from a crocodilian to a fish. A third prism keeps the apparent fish sign but shows a horned animal. [Follow the comparison and its counterexample](FINDINGS.md).

IndusLab tests proposed readings. It makes no claim to have deciphered the Indus script.

## Try it with no data or dependencies

Download the repository and open **[index.html](index.html)** in a browser. The six examples are invented. Click a code to find other objects bearing it, then filter by site, material or motif. The explorer works without a server or network requests.

With Python 3.10 or newer, run a miniature test of how duplicate objects can change an apparent association.

```sh
python3 studies/compare.py
python3 -m unittest discover -s tests
```

The demo starts with two fish pictures in three matching objects. After collapsing repeated designs, the same comparison gives one in two. Tests requiring the research catalogue are skipped when it is absent.

## Reproduce the research

The tools operate locally on a specific [Lipi snapshot](https://github.com/yajnadevam/lipi/tree/fc8813a52e183d19c441631dc26c33a4dccbea39). Use a copy you are authorized to access and process. No catalogue, translations, photographs, fonts or plates are included or downloaded by these scripts. [Input specifications and attribution](SOURCES.md).

From the repository root, choose one build command. Both validate the same input fingerprints. Existing generated outputs in `data/` and `results/` are replaced on reruns.

```sh
# Local source directory
python3 build.py --lipi /path/to/lipi

# Alternatively, with the three metadata files already in data/raw/
python3 build.py
```

Open `index.html`, select **Open local catalogue** and load `data/catalog.json`. Try `H-251` or `740-100-240`. Codes follow catalogue order in the explorer. The studies reverse eligible lines into a proposed reading order and keep faces separate. The explorer lists image references without loading pictures.

| Output | Contents |
|---|---|
| `data/indus.sqlite` | 4,695 catalogue object IDs, 5,680 transcriptions, 19,946 token positions |
| `data/csv/` | Tables, sign-by-material counts and 24 discrepancies between reported and parsed counts |
| `data/designs.csv` | Grouped inscriptions, motif fields and context for comparing designs |
| `data/catalog.json` | Local explorer input with reviewed links to 6,827 image paths across 2,552 IDs |

Run the research scripts in this order. Only the last statistical screen needs SciPy.

```sh
python3 studies/counted.py
python3 studies/compare.py --sample results/sample.csv
python3 studies/pictures.py
python3 -m unittest discover -s tests
# Optional, with sqlite3 installed
sqlite3 -header -column data/indus.sqlite < questions.sql
# Optional, in a virtual environment
python3 -m pip install -r requirements.txt
python3 studies/screen.py
```

[Findings and sample definitions](FINDINGS.md) · [Source and database notes](SOURCES.md) · [Contributing](CONTRIBUTING.md)

## Scope and license

This first release contains the explorer, database builder, image-link corrections and three exploratory studies. The local agent infrastructure, private logs, proposed dictionaries and archaeological reconstructions are outside this release. AI tools assisted with code and analysis. The comparisons use previously examined evidence.

[MIT](LICENSE) covers original IndusLab software and accompanying documentation. Third-party inputs retain their own terms. Keep input files and generated research tables out of public commits.
