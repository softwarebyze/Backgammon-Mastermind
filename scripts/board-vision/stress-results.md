# Tournament photo import stress results

**Human verification remains necessary.** A clean frame with separated disks
matched every point and the bar in 261 of 294 trials. A clean frame with
overlap matched in only 136 of 378 trials. Glare, arrows and covered pieces
remain major sources of missing checkers. A 15/15 total alone never proves
that the pieces are on the right points.

## Method

The [runner](README.md#photo-import-stress-test) uses 672 seeded simulations,
each rendered under six conditions. It crosses seven board finishes with
eight color pairs, three checker styles and four views. The same position
appears in all six conditions. Other slices use different seeds, so comparing
two color pairs also compares two sets of positions. Some failures informed
the fixes. These results measure regression coverage on synthetic images.
They cannot predict tournament accuracy.

The reader gets decoded JPEG pixels without corner hints. Exact requires all
24 stacks, both bar counts and no conflicts. A decline means no automatic
result. A conflict means both colors were assigned to one point, which blocks
import. Wrong at 15/15 means an incorrect position with full counts and no
conflicts. Other wrong includes partial positions a user could mistakenly
accept as having checkers borne off. Review is always required.

The dim condition combines reduced brightness, blur and compression.
Broadcast shrinks the board into a padded portrait frame. Hand uses a
fixed opaque shape that can hide pieces. Glare and arrow target a checker.
Overlap uses the renderer's spacing flag. Conditions are equally weighted.
Rows below describe overlapping slices of the same 4,032 frames.

| Slice | Frames | Exact | Rate | Declined | Conflicts | Wrong at 15/15 | Other wrong |
|---|---:|---:|---:|---:|---:|---:|---:|
| All | 4032 | 1130 | 28.0% | 276 | 70 | 0 | 2556 |
| arrow | 672 | 131 | 19.5% | 19 | 17 | 0 | 505 |
| broadcast | 672 | 239 | 35.6% | 121 | 13 | 0 | 299 |
| clean | 672 | 397 | 59.1% | 12 | 7 | 0 | 256 |
| dim | 672 | 307 | 45.7% | 94 | 1 | 0 | 270 |
| glare | 672 | 44 | 6.5% | 8 | 24 | 0 | 596 |
| hand | 672 | 12 | 1.8% | 22 | 8 | 0 | 630 |
| natural | 1008 | 276 | 27.4% | 92 | 12 | 0 | 628 |
| roll | 1008 | 274 | 27.2% | 60 | 15 | 0 | 659 |
| square | 1008 | 352 | 34.9% | 23 | 29 | 0 | 604 |
| tilt | 1008 | 228 | 22.6% | 101 | 14 | 0 | 665 |
| flat | 1344 | 345 | 25.7% | 81 | 14 | 0 | 904 |
| polished | 1344 | 412 | 30.7% | 96 | 26 | 0 | 810 |
| ridged | 1344 | 373 | 27.8% | 99 | 30 | 0 | 842 |
| amber | 504 | 159 | 31.5% | 37 | 3 | 0 | 305 |
| classic | 504 | 163 | 32.3% | 22 | 0 | 0 | 319 |
| close | 504 | 120 | 23.8% | 43 | 17 | 0 | 324 |
| honey | 504 | 99 | 19.6% | 35 | 5 | 0 | 365 |
| mint | 504 | 153 | 30.4% | 27 | 2 | 0 | 322 |
| ocean | 504 | 157 | 31.2% | 48 | 9 | 0 | 290 |
| ruby | 504 | 176 | 34.9% | 31 | 4 | 0 | 293 |
| vivid | 504 | 103 | 20.4% | 33 | 30 | 0 | 338 |
| burgundy | 576 | 152 | 26.4% | 25 | 9 | 0 | 390 |
| copper | 576 | 142 | 24.7% | 26 | 11 | 0 | 397 |
| navy-ivory | 576 | 180 | 31.2% | 15 | 17 | 0 | 364 |
| ochre | 576 | 178 | 30.9% | 51 | 3 | 0 | 344 |
| olive | 576 | 172 | 29.9% | 50 | 5 | 0 | 349 |
| slate | 576 | 146 | 25.3% | 75 | 9 | 0 | 346 |
| walnut | 576 | 160 | 27.8% | 34 | 16 | 0 | 366 |
| Bar occupied | 1662 | 487 | 29.3% | 115 | 15 | 0 | 1045 |
| Separated / clean | 294 | 261 | 88.8% | 3 | 0 | 0 | 30 |
| Separated / dim | 294 | 205 | 69.7% | 30 | 0 | 0 | 59 |
| Separated / broadcast | 294 | 164 | 55.8% | 42 | 1 | 0 | 87 |
| Separated / glare | 294 | 33 | 11.2% | 2 | 10 | 0 | 249 |
| Separated / arrow | 294 | 96 | 32.7% | 5 | 7 | 0 | 186 |
| Separated / hand | 294 | 7 | 2.4% | 5 | 0 | 0 | 282 |
| Overlap / clean | 378 | 136 | 36.0% | 9 | 7 | 0 | 226 |
| Overlap / dim | 378 | 102 | 27.0% | 64 | 1 | 0 | 211 |
| Overlap / broadcast | 378 | 75 | 19.8% | 79 | 12 | 0 | 212 |
| Overlap / glare | 378 | 11 | 2.9% | 6 | 14 | 0 | 347 |
| Overlap / arrow | 378 | 35 | 9.3% | 14 | 10 | 0 | 319 |
| Overlap / hand | 378 | 5 | 1.3% | 17 | 8 | 0 | 348 |

## Paired comparison with 231e907

On the same 1,344 polished frames, exact reads rose from 281 to 412.
Tilted views improved from 0 to 83 of 336 and dim views from 23 to 104
of 224. Glare regressed from 22 to 17 of 224. Declines fell from 381 to
96, so more partial reads also reached review. Wrong full-count reads
fell from three to zero. The other two finishes have no pre-change baseline.
