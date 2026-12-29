# Gothic Sheets

**[Die vierte Raute · The fourth lozenge](https://sqa2022.github.io/gothic-sheets/)**  
Qi-An Sun · Vienna architectural drawings · December 2026 · German and English

Drei Wiener Baurisse zeigen fast dasselbe Gewölbe. Am rechten Ende des gezeichneten Feldes ist eine Raute einmal so groß wie die übrigen, einmal um ein Viertel kleiner und einmal gar nicht als geschlossene Linie zu sehen. Wie lässt sich diese Beobachtung am Blatt überprüfen?

**[What travels with a design?](https://sqa2022.github.io/gothic-sheets/#transfer)** · Compare 13 sheets in five groups. Two central circles predict four others in two Meisenheim drawings within 1% of their spacing on average. A pair of star vaults shares a watermark reference yet differs by 14% in linear size. [Two reverse drawings](https://sqa2022.github.io/gothic-sheets/#transfer/Choir) connect the lozenge group and Meisenheim through the choir of St Stephen’s. Read the [measurement protocol](protocol/transfer-notes.md) or inspect [all 12 within-group comparisons](results/transfers.csv).

For a first reading without the labels, [measure twelve details](https://sqa2022.github.io/gothic-sheets/#measure) before opening the essay. The exercise shuffles the details, withholds their identities and displays no reference marks. Click left, top, right and bottom or record an open or uncertain contour. After the twelfth detail, export the observations with source pixel coordinates, order and calculated diameters. Work stays in the browser tab. The exercise uses the same four corners for rectification as the study, so the new observations concern the internal marks.

Start with [the three plans](https://sqa2022.github.io/gothic-sheets/#essay), [overlay two drawings](https://sqa2022.github.io/gothic-sheets/#view/HZ-16915r/HZ-16906r), [turn a sheet over](https://sqa2022.github.io/gothic-sheets/#view/HZ-16984r) or [browse the catalogue](https://sqa2022.github.io/gothic-sheets/#catalog). The EN switch changes the interface and essay. Source inscriptions, catalogue titles and archival descriptions retain their original language.

## A question for the drawing room

The Academy identifies [HZ 16915r](https://collection.kunstsammlungenakademie.at.zetcom.net/de/collection/item/16741/) as the nave of St Stephen’s in Vienna. It describes [HZ 16906r](https://collection.kunstsammlungenakademie.at.zetcom.net/de/collection/item/16725/) as two choir bays at an unknown site and [HZ 16955r](https://collection.kunstsammlungenakademie.at.zetcom.net/de/collection/item/16955/) as a two-bay vault. [The back of HZ 16906](https://collection.kunstsammlungenakademie.at.zetcom.net/de/collection/item/16726/) has a study of the choir of St Stephen’s. How much can the geometry tell us about the circulation of this design?

| Academy record | A–C median | D | D relative to median | Range of contrast along the four arms at D |
| --- | ---: | ---: | ---: | ---: |
| HZ 16915r | 0.998 | 1.030 | 103% | 10.86–21.80 |
| HZ 16906r | 1.009 | 0.737 | 73% | 11.38–36.83 |
| HZ 16955r | 0.945 | — | no closed contour visible | 0.88–1.84 |

The [frame corners](protocol/survey.json) define a 12 × 8 grid. Diameters are means of two diagonals in grid units. D is the right-hand end **as photographed**. The positions do not imply the direction in which the drawing was made. All three pairwise [median offsets](results/three-plans.json) across 24 unused inner junctions are below 0.82% of the short side. Each time the four entire cells are masked, the other two designs occupy the first two places among 407 eligible other records. [Inspect all three rankings](https://sqa2022.github.io/gothic-sheets/#essay), including very close reverse-side matches. Two mask sizes and repeated queries on the same sheets are sensitivity checks.

The four external sides remain distinctly visible at D on HZ 16955r, unlike the four short connectors within them. [The line search](results/line-test.csv) and [arm test](results/arms.csv) give a curator a precise target for examination in raking light. All three records mention blind ruling. A ruling, an erasure and a drawing left open are different material possibilities. A common scheme alone cannot settle site, hand, sequence or transfer technique. This exploratory study quantifies the variation. Historical priority for associating the plans would require a review of the full printed catalogue and specialist literature.

### Turning the comparison over

On each [reverse photograph](results/verso.json) the positions are transferred from the front using a fresh affine fit to even-grid matches above and below the motif band. Their centres are more than 114 pixels from all four station ordinates on a 768-square grid. The identical diagonal detector then reads these sites without using the interior landmarks. [All 84 readings](results/verso.csv) include the displaced controls.

| Mirrored reverse | A | B | C | D | Highest of 24 controls |
| --- | ---: | ---: | ---: | ---: | ---: |
| HZ 16915v | 2.41 | 2.35 | 2.17 | 1.84 | 1.23 |
| HZ 16906v | 1.82 | 1.07 | 1.60 | 1.12 | 0.70 |
| HZ 16955v | 3.28 | 2.53 | 2.87 | 0.49 | 1.79 |

Use the controls from each photograph separately. All eleven visible positions clear the corresponding maximum. D on HZ 16955v falls below it. This is a second view of the same paper. The optional display contrast has no effect on these measurements.

## Two faces of one support

The second investigation has its own [design](protocol/plan.md), [scoring rules](protocol/scoring.md), [split](protocol/split.json) and [input hashes](protocol/lock.json). These were frozen locally before evaluation. The earlier inventory inspection and the later three-plan study are separate from the held-out retrieval test.

* The set has 425 records, 422 distinct photographs, 139 designated recto/verso pairs and 147 further records. The 418 records in the range HZ 16816–17096 are supplemented by seven comparisons listed in `collect.py`. The three nineteenth-century records are controls. This selection is defined by identifiers, independently of published historical totals.
* On 100 held-out rectos against the other 424 records, reflected texture plus photo shape placed the designated reverse first 99 times and within five 100 times. Reflected texture alone reached 100. Size metadata alone reached 98. Our combined procedure misses HZ 16992r at rank one. [Individual ranks](results/ranks.csv) · [summary](results/summary.json).
* The stricter two-way rule proposed 97 correct held-out links. Removing all known links exposes [six further candidates](results/no-mate.json), including reused photographs. The [colour check](results/support.csv) is a follow-up. The [supplement](results/outside.csv) finds seven of nine further pairs in first place in an expanded gallery from the same institution.
* For HZ 16984 the catalogue gives 309 × 439 and 309 × 409 mm. Two methods put the two paper ratios near 1.42, favouring 439/309. This warrants checking the original inventory. [Profile readings](results/profile-check.csv) · [paper edges](results/outlines.json) · [watermark locations](results/watermarks.csv) · [Piccard cross-references](results/piccard.csv).

## Run locally

Open `index.html` in a modern browser with JavaScript enabled. There is no build step. Unpack the full repository to keep the photographs and data available offline. Review notes are stored in the browser when available. Export them from the catalogue before switching browser, device or origin.

For computation, use an isolated environment with Python 3.10 and the pinned packages. The release contains the inputs for these commands, including the 18 supplementary images. Running the analysis rewrites results. Work in a copy.

```sh
python -m pip install -r requirements.txt
python check.py
python design.py
python evaluate.py
python align.py
python geometry.py
python review.py
python support.py
python outside.py
python references.py
python discover.py
python vault.py
python arms.py
python verso.py
python pattern.py
python atlas.py
python transfers.py
python check.py
```

The data are UTF-8. Set `PYTHONUTF8=1` on systems with a legacy default encoding. Slight numerical differences can occur with different CPU kernels. `check.py` checks the photographs, frozen inputs, rank counts and central claims. `source.py` loads a reduced export with only the 443 records needed. [Origin](data/origin.json) identifies the complete Kulturpool member used to select them. The optional acquisition routines refer to changing upstream services and a private working snapshot index. They are unnecessary for the offline workflow.

## Reading the evidence

* Locations in [survey.json](protocol/survey.json) use original JPEG pixels from the top left. [Landmarks](results/landmarks.csv) include the projected coordinates. [Stations](results/stations.csv) preserve the missing observation. A blank is not a zero.
* The [discovery table](results/cross-sheet.csv) retains the first 250 comparisons plus pairs linked directly or through another catalogue entry. In the post-discovery searches, `masked-*.csv` hides four discs and `rim-*.csv` hides four larger cells. A blank score means no tested template fitted. Remove the query stem including both faces to compare different supports. `vault_title` marks the narrower title-based subset. The ranks in the essay use every eligible title.
* [Registration](results/alignment.json) uses normalized photo coordinates. The second photograph is reflected and rotated before applying the comparison. See `align.py` for the direction, sample split and residuals on the 768 × 768 grid. The local name HZ-17056b distinguishes a second photograph under HZ 17056.
* [Graph edges](results/edges.csv) distinguish catalogue links, pairs, inferred catalogue facets and a geometric hypothesis. Dates and place facets are browsing aids. The [original record extracts](data/details/) preserve the wording. Volume references are checked against [Piccard Print Online](https://wzma.at/PPO.php?vol=6) by motif and index number. No watermark illustrations are reproduced.

## Sources, credits and reuse

* Photographs and catalogue entries © Kupferstichkabinett der Akademie der bildenden Künste Wien, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [425 main credits](results/credits.csv) and [18 further credits](results/other-credits.csv) identify titles, URLs, dates and file hashes. Source photographs are unchanged. The viewer selects details, mirrors, aligns, scales, masks and overlays measurement guides.
* [Additional sources](data/supplement/index.json) list the Academy photograph of HZ 17056 (CC BY 4.0) and Friedrich von Schmidt’s 1881 plan, Wien Museum, inv. 157226 ([CC0](https://creativecommons.org/publicdomain/zero/1.0/)). Schmidt’s plan documents the piers. It omits the rib pattern.
* [Kulturpool](https://api.kulturpool.at/reference/datensets/) provides the export. [Academy research project](https://www.akbild.ac.at/de/forschung/projekte/forschungsprojekte/2011-2009/akbild_event.2014-05-22.8888521566?set_language=de) · [Böker, Architektur der Gotik (2005)](https://pustet.at/buecher/kultur-geschichte/architektur/architektur-der-gotik-gothic-architecture/) · [Tracing the Past](https://www.tracingthepast.org.uk/2021/04/07/designing_plans/) · [The Met, Reconstructing a Gothic Vault Design](https://www.metmuseum.org/perspectives/reconstructing-a-gothic-vault-design).
* Original text, measurements and annotations © Qi-An Sun, 2026, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Original software [MIT](LICENSE). Retain the separate credits above when reusing source material.
