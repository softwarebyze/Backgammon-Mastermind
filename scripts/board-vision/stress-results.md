# Tournament photo import stress results

**Human verification remains necessary.** A clean frame with separated disks
matched every point and the bar in 262 of 294 trials. A clean frame with
overlap matched in only 140 of 378 trials. Glare, arrows and covered pieces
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
| All | 4032 | 1142 | 28.3% | 276 | 70 | 0 | 2544 |
| arrow | 672 | 133 | 19.8% | 19 | 17 | 0 | 503 |
| broadcast | 672 | 242 | 36.0% | 121 | 13 | 0 | 296 |
| clean | 672 | 402 | 59.8% | 12 | 7 | 0 | 251 |
| dim | 672 | 309 | 46.0% | 94 | 1 | 0 | 268 |
| glare | 672 | 44 | 6.5% | 8 | 24 | 0 | 596 |
| hand | 672 | 12 | 1.8% | 22 | 8 | 0 | 630 |
| natural | 1008 | 285 | 28.3% | 92 | 12 | 0 | 619 |
| roll | 1008 | 277 | 27.5% | 60 | 15 | 0 | 656 |
| square | 1008 | 352 | 34.9% | 23 | 29 | 0 | 604 |
| tilt | 1008 | 228 | 22.6% | 101 | 14 | 0 | 665 |
| flat | 1344 | 351 | 26.1% | 81 | 14 | 0 | 898 |
| polished | 1344 | 418 | 31.1% | 96 | 26 | 0 | 804 |
| ridged | 1344 | 373 | 27.8% | 99 | 30 | 0 | 842 |
| amber | 504 | 163 | 32.3% | 37 | 3 | 0 | 301 |
| classic | 504 | 167 | 33.1% | 22 | 0 | 0 | 315 |
| close | 504 | 120 | 23.8% | 43 | 17 | 0 | 324 |
| honey | 504 | 101 | 20.0% | 35 | 5 | 0 | 363 |
| mint | 504 | 153 | 30.4% | 27 | 2 | 0 | 322 |
| ocean | 504 | 157 | 31.2% | 48 | 9 | 0 | 290 |
| ruby | 504 | 176 | 34.9% | 31 | 4 | 0 | 293 |
| vivid | 504 | 105 | 20.8% | 33 | 30 | 0 | 336 |
| burgundy | 576 | 152 | 26.4% | 25 | 9 | 0 | 390 |
| copper | 576 | 146 | 25.3% | 26 | 11 | 0 | 393 |
| navy-ivory | 576 | 182 | 31.6% | 15 | 17 | 0 | 362 |
| ochre | 576 | 178 | 30.9% | 51 | 3 | 0 | 344 |
| olive | 576 | 174 | 30.2% | 50 | 5 | 0 | 347 |
| slate | 576 | 147 | 25.5% | 75 | 9 | 0 | 345 |
| walnut | 576 | 163 | 28.3% | 34 | 16 | 0 | 363 |
| Bar occupied | 1662 | 487 | 29.3% | 115 | 15 | 0 | 1045 |
| Separated / clean | 294 | 262 | 89.1% | 3 | 0 | 0 | 29 |
| Separated / dim | 294 | 206 | 70.1% | 30 | 0 | 0 | 58 |
| Separated / broadcast | 294 | 167 | 56.8% | 42 | 1 | 0 | 84 |
| Separated / glare | 294 | 33 | 11.2% | 2 | 10 | 0 | 249 |
| Separated / arrow | 294 | 97 | 33.0% | 5 | 7 | 0 | 185 |
| Separated / hand | 294 | 7 | 2.4% | 5 | 0 | 0 | 282 |
| Overlap / clean | 378 | 140 | 37.0% | 9 | 7 | 0 | 222 |
| Overlap / dim | 378 | 103 | 27.2% | 64 | 1 | 0 | 210 |
| Overlap / broadcast | 378 | 75 | 19.8% | 79 | 12 | 0 | 212 |
| Overlap / glare | 378 | 11 | 2.9% | 6 | 14 | 0 | 347 |
| Overlap / arrow | 378 | 36 | 9.5% | 14 | 10 | 0 | 318 |
| Overlap / hand | 378 | 5 | 1.3% | 17 | 8 | 0 | 348 |

## Paired comparison with 231e907

On the same 1,344 polished frames, exact reads rose from 281 to 418.
Tilted views improved from 0 to 83 of 336 and dim views from 23 to 105
of 224. Glare regressed from 22 to 17 of 224. Declines fell from 381 to
96, so more partial reads also reached review. Wrong full-count reads
fell from three to zero. The other two finishes have no pre-change baseline.
