# What travels with a design?

Five comparisons of vault plans · Qi-An Sun · 2026

[Open the bilingual plates](https://sqa2022.github.io/gothic-sheets/#transfer). The [readings](transfers.json) are pixel coordinates. The [results](../results/transfers.json) add dimensions, scores and coordinates for the overlays. Run `python transfers.py` from the repository root, then `python check.py`. The only additional reference photograph is the [1881 sheet in the Wien Museum](../data/supplement/index.json), already included with the study.

## Scope

The 13 sheets form five purposively selected groups. The comparison grew out of the three lozenge drawings, catalogue references, repeated buildings and visual inspection. Some designs were explicitly linked in the catalogue. The question here is which features survive a change of scale or a change of detail. These cases do not estimate the prevalence of copying. The held-out test of recto/verso retrieval has a separate protocol and supplies no independent validation for these constructions.

| Group | Basis for comparison | Features read separately from the field corners |
|---|---|---|
| Three lozenge plans | image search and inspection | 24 internal intersections |
| Pressburg | reciprocal catalogue links | eight piers and ten crossings |
| Monzingen | two plans of the baptismal chapel | four discs and four crossings |
| Star | reciprocal catalogue links | 16 nodes and the middle circle |
| Meisenheim | the Academy links HZ 16883 to three other plans | six common boss centres |

Read the short code as an Academy inventory number. The [catalogue](../results/catalogue.csv) supplies the photograph, source and descriptive fields. [Paper](../results/paper.csv) retains the full date strings. A date of design can differ from the catalogued date of a copy. Meder numbers refer to watermark descriptions in the records. For the counts we remove the final r or v and deduplicate within each number, leaving 286 inventory stems across the study. There is no measurement of a mould or chain lines. HZ 16906r says *nicht vorhanden* and HZ 17068r lacks that field. The two cases are distinguishable in the source data.

## Measuring scale

On each photograph I read paper edges near the middle of its four sides. Their horizontal and vertical distances divided into the respective catalogue dimensions give two scale estimates. Projected outer corners extend interrupted rules where necessary. Each field dimension is the mean of the corresponding two axis spans. HZ 17020r starts at bottom right to match the orientation of the two wall details. For the lozenge plans the four corners and internal nodes come from [the original survey](survey.json).

[Pairwise results](../results/transfers.csv) compare two ways of aligning the plans. A four-corner projective map sends each field to a unit square. In the free-size comparison I convert both sets of internal coordinates to the mean dimensions of the two fields. The reported percentage divides the median distance by the shorter of those dimensions. The fixed-size comparison centres the two rectified fields, each at its own estimated dimensions. Both procedures correct skew and use the same four corners. The term “same size” here describes a test of extent. The photographs cannot establish the physical act of tracing.

For a field span F in pixels, paper dimension P in pixels and catalogue size M in mm, the sensitivity range is (F−8)(M−1)/(P+10) to (F+8)(M+1)/(P−10). This allows four pixels per field edge, five per paper edge and one millimetre per recorded dimension. A gap of zero denotes overlap. The JSON also supplies scales from the width and height alone. These scenarios do not model all paper shrinkage or photographic distortion.

## Meisenheim

Take the two inner circles as (0,0) and (1,0) in the paper plane. Each triangular base extends half a unit outwards. The four tips then have x coordinates −¼ and 1¼. The equilateral model puts their y coordinates at ±√3/4. An equal-height alternative puts them at ±½. The average Euclidean distance to the four observed centres is in percent of the central interval. The two models were selected on seeing the drawings. They are candidate constructions, with no claim to exhaust the workshop's options.

[Five readings](../results/triangles.csv) compare manual readings, local ring fitting, raw pixels, the axial search and a perturbation check. For the last check a fixed seed gives 4,096 uniform perturbations per sheet, independently varying six readings by up to three pixels per coordinate and paper calibration as above. The preferred model persisted in 4,096, 4,096, 4,096 and 4,072 cases in catalogue order. These are sensitivity trials on four drawings.

The [axis search](../results/axis.csv) uses only the two inner centres for prediction. Each of four search windows lies midway between the model positions and extends 7.5% of the central pixel interval on either side, with two-pixel grid steps and a final local search. At each trial circle, 96 rays measure grey-level contrast against flanks three pixels away. We maximise median contrast over candidate centres and radii near 4.9–10.5% of the interval. The observed corners enter only in the final comparison. The [ring table](../results/rings.csv) also tests two outer stations on the horizontal axis at −½ and 1½. Local relief, ornament, line weight and wear all affect this score.

[Pairwise residuals](../results/bosses.csv) compare the four remaining points after aligning only the central pair. HZ 16962r and 17053r give a mean separation of 1.29% from the point readings. All five other pairings exceed 4.69%. Ring fitting preserves the closest pairing. A common geometric rule or intermediate pattern could account for the agreement. A direct parent and child relationship remains open.

## The star

On an 860-unit square, test the routes from (2/3, 0.7667) to (½, 1), from (0.5667, 2/3) to (⅓, 1) and from the first start to the second end. Turn these three routes through four right-angle orientations and reflect each. Two sheets yield 16 positions and 48 route readings. For each route, use the median of 141 grey-level contrasts over the middle 74% of the segment against flanks three pixels away. The two endpoints can shift independently along the normal. [Three search widths](../results/star.csv) and [three colour channels](../results/star-colour.csv) preserve the exceptional lower connection on HZ 16965. All three channels derive from one photograph. A nearby tear gives a reason to examine the sheet in raking light before interpreting the mark as a deliberate correction.

## The Vienna choir

The Academy identifies the drawings on the backs of HZ 16906 and HZ 17053 as choir fragments of St Stephen’s. I chose the matching profiles by eye. Rotate the second through 180° and translate its second vertex to the corresponding point on the first. The other four points test that correspondence with the paper calibrations fixed. Neither scale nor angle was optimised. A second return on HZ 17053v and a further cropped cap show repetition within the sheet. Consequently a close profile match cannot identify a unique buttress, a physical join or the intended site of the drawing on the other side.

[Profile readings](../results/choir.csv) use three early profiles and the two ends of each of four diagonal runs in Friedrich von Schmidt’s 1881 schematic plan, Wien Museum 157226. Measure the cap between its two outer corners and divide by the adjacent diagonal between the two roots of the projections. The eight ends share four denominators. Bounds allow two pixels per vertex coordinate with calibration held fixed. The [coordinates](transfers.json) for Schmidt are relative to the crop starting at (1190,650) in the original 3500 × 4755 photograph. The comparison of directions follows a separate 12-edge path around the re-entrant corner, with no rotation or fitted alignment. Similar directions and different relative cap widths describe two drawing conventions. They cannot quantify a change to the masonry.

All photograph credits and rights appear in [credits.csv](../results/credits.csv) and the [supplement](../data/supplement/index.json). Measurements, diagrams and text © Qi-An Sun, CC BY 4.0.
