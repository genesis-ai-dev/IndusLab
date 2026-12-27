# Input contract and provenance

The input is the [Lipi tree by yajnadevam](https://github.com/yajnadevam/lipi/tree/fc8813a52e183d19c441631dc26c33a4dccbea39), revision `fc8813a52e183d19c441631dc26c33a4dccbea39`. It is a third-party compilation. The build selects its archaeological metadata and coded transcriptions through column 35. It discards later interpretation fields. This project does not endorse the source's proposed decipherment.

No explicit redistribution license was found in the pinned tree. Supply only inputs you have permission to use. For the directory option the builder reads the first two files below and enumerates filenames in `public/seal_images/`. It never reads image bytes. The metadata-only option expects these local paths.

| Under `data/raw/` | Source |
|---|---|
| `inscriptions.csv` | `src/assets/data/inscriptions.csv` |
| `mapping.json` | `src/assets/data/seal_id_and_image_mapping.json` |
| `tree.json` | GitHub recursive Git tree JSON for the pinned revision with sha, truncated and tree fields |

[source.py](source.py) verifies the CSV and map bytes and a SHA-256 digest of sorted filenames, separated by newlines without a trailing newline. The metadata-only option also checks the revision and rejects truncated trees.

## What the database counts

- The part before the decimal in a source record ID defines an object group. Multiple faces can share an ID. Related molds, duplicate entries and impressions complicate physical object counts.
- `tokens` uses one-based positions. Slash starts a new segment. 000 and 999 stay in the raw sequence but are excluded from resolved sign counts. The 712 distinct resolved codes belong to this catalogue. Other editions use other numbering systems.
- `images` holds the 8,722 raw path records. Filename matches are provisional. `reviewed_images` holds linked paths after applying [our decisions](review/links.csv). A path link does not establish identification of every object in a photograph.
- To inspect a decision, compute SHA-256 of the UTF-8 string `images/<filename>` including its extension. The decision file contains 26 caption reviews, 209 recovered links, three duplicate redirects and one omitted impression. Original associations remain available. For the H-356 redirects see [Corpus of Indus Seals and Inscriptions, volume I, p. 372](https://rarebooksocietyofindia.org/book_archive/CorpusVol1.pdf#page=408). H-354 and H-356 share the inventory reference ASI 63.11.131. This image correction does not merge inscription IDs.
- `count_review` exposes disagreements. `object_signs` counts a code once per object, while `tokens` retains repeated occurrences. `sign_material` reports prevalence with denominators.

For further comparison see the [Interactive Corpus of Indus Texts](https://epigraphica.de/indus/menueindus.htm). When citing results include the source revision, IndusLab commit, inclusion rules and object IDs. Distinguish a catalogue motif from a direct reading of a photograph.
