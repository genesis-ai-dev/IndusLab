# Can a picture identify a noun?

These are exploratory comparisons on previously examined records. The key question is whether the **same object** links a number-like expression, a sign group and a picture. Codes below use proposed reading order. A U is catalogue code 700. The readings two, three and four beside it are working assumptions. The unit and language are unknown.

## A one-sign change and a counterexample

Three Harappa prisms share two strokes beside U and a label ending in 740 400.

| Catalogue ID | Earlier signs | Picture classification |
|---|---|---|
| H-1931 | 791 176 | Crocodilian |
| H-2201 | 240 176 | Fish |
| H-251 | 240 100 | Gaur |

The first two rows suggest a test of 240 as a fish identifier. The third retains 240 while the animal changes. A fixed correspondence fails here. The objects also differ in material, production technique or recorded direction. The comparison cannot decide what 240 means.

**Reproduce** with `studies/counted.py`. See `results/prism_pairs.csv`. The 288-object sample keeps Harappa tablets of types TAB:I and TAB:B with complete bounded records, one distinct standalone 032, 033 or 034 beside U in either order, and one distinct other label. It treats identical combinations of type, shape, image, amount and label as one design for pair comparisons.

## Another candidate and the importance of the denominator

Among 25 incised prisms in that sample, all four with labels beginning 025 032 740 or 027 032 740 have a recorded fish, compared with three of 21 others. Restricting to recorded pictures and collapsing repeated designs gives three of three versus three of nine. The two starting signs are grouped for this test only. Their equivalence is unknown.

- H-2206 and H-2209 have different apparent quantities and differ in the presence of a final 400.
- H-2204 and H-2208 share a label and amount. H-2207 is a closely related example excluded by the single-group rule because its apparent four is split into one and three. An earlier internal comparison admitted split tallies and used different duplicate and face filters. Its five matches among 24 prisms should not be pooled with this sample.
- H-303 and H-917 carry the longer 027 label on rectangles with no recorded fish. A rectangle also offers less space for a third illustration.

See [Meadow and Kenoyer, excavation report, discussion of Fig. 10.5–8](https://www.harappa.com/sites/default/files/pdf/Kenoyer1997_Excavations%20at%20Harappa%201994-1995%20New%20Perspective.pdf#page=25). Catalogue assignments were used here. The association could reflect a workshop convention, a series mark, a group or a commodity. The sample is small and the family was selected after inspecting the data.

**Reproduce** with `python3 studies/compare.py --sample results/sample.csv`. Without the flag the examples are synthetic.

## Shape, picture and quantity

In `studies/pictures.py`, the candidate group 817 368 690 and possible 365 variant occur on fish-shaped objects and separately alongside U quantities. The two clues do not coincide on a single counted fish-shaped tablet. A fish-shaped object, a fish illustration and a fish-like sign are distinct observations. Check `results/audit.csv` and `results/examples.csv` for individual cases. This script excludes the withdrawn H-356 reference and checks U sequences within bounded records.

## A broader test on seals

`studies/screen.py` uses a different, explicitly directional sample. It requires a whole face ending in U after one group of two to four tall strokes in proposed reading order, with another label recurring at different counts. It considers other labels even on objects with more than two recorded faces.

The 24 recurring labels contain 127 distinct fragments of one to three signs. Twelve fragments also precede 740 with and without a 760 or 090 modification elsewhere in the catalogue. Among 1,104 distinct site-and-text combinations on illustrated square seals, we tested those 12 fragments against 23 motif categories. Six combinations with conflicting motif labels were excluded.

The test fixes the margins within each site and convolves the resulting hypergeometric distributions. None of the 276 one-sided comparisons passed a Bonferroni correction at 0.05. This screen tests a restricted set of fragments. The 025 032 candidate lacks the required ending variants and was outside that set. See `results/seal_results.csv` for raw counts and the sensitivity check excluding the largest site.

## A prediction for new evidence

Before examining the spare face of another independently excavated incised prism with 025 032 740, an optional 400 and a U tally, predict a fish. Score 027 separately. Record every eligible case, including a contrary image or a damaged face. A confirmed prediction would support a design association. A stronger commodity test would require independently identified contents and matched controls.
